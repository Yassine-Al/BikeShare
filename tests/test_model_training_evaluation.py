"""Contrôles essentiels des phases 6/7, sans modifier les artefacts validés."""
import ast
import copy
import hashlib
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest
from sklearn import metrics as reference_metrics
from threadpoolctl import threadpool_limits

from scripts.validate_data_dictionary import strict_json_load
from src import metrics
from src.evaluation import grouped_errors, predict_observation, run_evaluation
from src.linear_regression import LinearRegressionScratch
from src.preprocessing import SOURCE_FEATURES
from src.training import (PreparedArtifacts, conditioning, load_selection, prediction_metrics,
    relative_improvement, run_training, select_variant, sha256)

ROOT = Path(__file__).resolve().parents[1]


def test_metrics_exact_values_and_independent_sklearn():
    y, prediction = np.array([1., 2., 4.]), np.array([2., 2., 1.])
    result = metrics.regression_metrics(y, prediction)
    assert result['mae'] == pytest.approx(4/3)
    assert result['mse'] == pytest.approx(10/3)
    assert result['rmse'] == pytest.approx(np.sqrt(10/3))
    assert result['r2'] == pytest.approx(1-10/(14/3))
    for first, second in [(metrics.mean_absolute_error, reference_metrics.mean_absolute_error),
            (metrics.mean_squared_error, reference_metrics.mean_squared_error),
            (metrics.root_mean_squared_error, reference_metrics.root_mean_squared_error),
            (metrics.r2_score, reference_metrics.r2_score)]:
        assert first(y, prediction) == pytest.approx(second(y, prediction))


def test_metrics_invalid_inputs_and_constant_r2_explicit():
    for y, prediction in [([], []), ([[1]], [1]), ([1, 2], [1]), ([1, np.nan], [1, 2]),
            ([1, 2], [1, np.inf]), (['1'], [1]), ([True], [1]), ([1j], [1])]:
        with pytest.raises(ValueError):
            metrics.regression_metrics(y, prediction)
    assert metrics.regression_metrics([2, 2], [1, 3])['r2'] is None
    with pytest.raises(ValueError, match='indéfini'):
        metrics.r2_score([2, 2], [2, 2])
    with pytest.raises(FloatingPointError):
        metrics.mean_squared_error([1e308], [-1e308])


@pytest.fixture
def prepared_copy(tmp_path):
    for name in ['data', 'config', 'models/preprocessors']:
        shutil.copytree(ROOT/name, tmp_path/name)
    (tmp_path/'reports').mkdir()
    shutil.copy2(ROOT/'reports/preprocessing_summary.json', tmp_path/'reports/preprocessing_summary.json')
    return tmp_path


def test_loading_train_validation_alignment_and_no_test_access(monkeypatch):
    original = np.load
    opened = []
    def guarded(path, **kwargs):
        opened.append(str(path))
        assert 'test' not in Path(path).name
        return original(path, **kwargs)
    monkeypatch.setattr(np, 'load', guarded)
    artifacts = PreparedArtifacts(ROOT)
    train, validation = artifacts.load('train'), artifacts.load('validation')
    assert train.X['V1'].shape == (12163, 11)
    assert train.X['V2'].shape == (12163, 56)
    assert len(validation.y) == 2616 and len(opened) == 6
    assert train.rows['timestamp'].max() < validation.rows['timestamp'].min()
    assert not train.X['V1'].flags.writeable and not train.y.flags.writeable
    assert train.y.dtype == np.int64 and train.X['V2'].dtype == np.float64


def test_loader_hash_tampering_and_test_gate(prepared_copy, monkeypatch):
    artifacts = PreparedArtifacts(prepared_copy)
    def forbidden(*args, **kwargs):
        raise AssertionError('Aucune valeur ne doit être chargée avant le verrouillage')
    monkeypatch.setattr(np, 'load', forbidden)
    with pytest.raises(ValueError, match='non verrouillée'):
        artifacts.load('test')
    monkeypatch.undo()
    path = prepared_copy/'data/processed/V1/train.npy'
    with path.open('ab') as target:
        target.write(b'changed')
    with pytest.raises(ValueError, match='Empreinte'):
        artifacts.load('train')


def test_selection_validation_only_tie_rule_and_negative_improvement():
    assert select_variant({'V1': 10., 'V2': 9.}) == 'V2'
    assert select_variant({'V1': 10., 'V2': 10.-1e-10}) == 'V1'
    assert relative_improvement(10, 12) == pytest.approx(-20)
    assert relative_improvement(0, 0) is None
    with pytest.raises(ValueError):
        select_variant({'V1': np.nan, 'V2': 10})
    source = ast.parse((ROOT/'src/training.py').read_text(encoding='utf-8'))
    run = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == 'run_training')
    loads = [node.args[0].value for node in ast.walk(run) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == 'load'
        and isinstance(node.func.value, ast.Name) and node.func.value.id == 'artifacts']
    assert loads == ['train', 'validation']
    evaluation = ast.parse((ROOT/'src/evaluation.py').read_text(encoding='utf-8'))
    assert not any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        and node.func.attr == 'fit' for node in ast.walk(evaluation))


def test_conditioning_hessian_stability_and_clipping_policy():
    X = np.array([[-1., -1.], [-1., 1.], [1., -1.], [1., 1.]])
    diagnostic = conditioning(X)
    assert diagnostic['L'] == pytest.approx(2)
    assert diagnostic['lambda_min'] == pytest.approx(2)
    assert diagnostic['rank_with_bias'] == 3
    assert 1.5/diagnostic['L'] < diagnostic['stable_alpha_upper_bound_exclusive']
    result = prediction_metrics(np.array([0., 2., 3.]), np.array([-2., 1., 4.]))
    assert result['negative_count'] == 1
    assert result['non_negative']['mae'] < result['raw']['mae']


def test_locked_selection_seal_and_saved_models():
    selection = load_selection(ROOT)
    assert selection['test_targets_loaded'] is False
    assert selection['refit_train_validation'] is False
    training = strict_json_load(ROOT/'reports/training_summary.json')
    expected = select_variant({v: training['comparisons'][v]['validation']['raw']['mae'] for v in ['V1', 'V2']})
    assert selection['selected_model'] == expected
    for variant in ['V1', 'V2']:
        model = LinearRegressionScratch.load(ROOT/selection['models'][variant]['artifact']['path'])
        assert model.feature_names_ == selection['models'][variant]['feature_names']
        assert model.loss_history_[-1] == training['variants'][variant]['selected_training']['final_cost']


def test_tampered_selection_rejected(tmp_path):
    target = tmp_path/'models/trained'
    target.mkdir(parents=True)
    document = strict_json_load(ROOT/'models/trained/selection_manifest.json')
    document['selected_model'] = 'V1' if document['selected_model'] == 'V2' else 'V2'
    from src.preprocessing import json_bytes
    (target/'selection_manifest.json').write_bytes(json_bytes(document))
    with pytest.raises(ValueError, match='Intégrité'):
        load_selection(tmp_path)


def test_saved_pipeline_real_single_train_observation():
    training = strict_json_load(ROOT/'reports/training_summary.json')
    variant = training['selected_model']
    entry = training['variants'][variant]
    observation = pd.DataFrame([entry['raw_train_observation']])
    assert set(observation) == set(SOURCE_FEATURES)
    result = predict_observation(ROOT, observation)
    assert result['raw'] == entry['raw_train_observation_prediction']
    assert result['non_negative'] == max(0., result['raw'])
    assert isinstance(result['display_integer'], int)
    with pytest.raises(ValueError):
        predict_observation(ROOT, pd.concat([observation, observation]))


def test_cached_reruns_never_refit_or_reload_test(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Aucun refit ni rechargement des valeurs test')
    monkeypatch.setattr(LinearRegressionScratch, 'fit', forbidden)
    monkeypatch.setattr(PreparedArtifacts, 'load', forbidden)
    assert run_training(ROOT)['selected_model'] == run_evaluation(ROOT)['selected_model_before_test']


def test_evaluation_reports_metrics_lock_and_registry_consistency():
    report = run_evaluation(ROOT)
    registry = strict_json_load(ROOT/'models/trained/model_registry.json')
    selection = load_selection(ROOT)
    assert registry['principal_model'] == selection['selected_model'] == report['selected_model_before_test']
    assert report['selection_locked_at_utc'] < report['test_load_started_at_utc']
    assert sha256(ROOT/'models/trained/selection_manifest.json') == report['selection_manifest_sha256']
    frame = pd.read_csv(ROOT/'reports/model_test_predictions.csv')
    for name, scores in report['comparisons'].items():
        prediction = frame['prediction_'+name.replace(' ', '_')].to_numpy()
        y = frame['cnt'].to_numpy()
        for policy in ['raw', 'non_negative']:
            values = prediction if policy == 'raw' else np.maximum(0, prediction)
            observed = metrics.regression_metrics(y, values)
            for metric, value in observed.items():
                assert scores[policy][metric] == pytest.approx(value, rel=1e-12, abs=1e-10)
            assert scores[policy]['mae'] == pytest.approx(reference_metrics.mean_absolute_error(y, values))
            assert scores[policy]['mse'] == pytest.approx(reference_metrics.mean_squared_error(y, values))
            assert scores[policy]['rmse'] == pytest.approx(reference_metrics.root_mean_squared_error(y, values))
            assert scores[policy]['r2'] == pytest.approx(reference_metrics.r2_score(y, values))
        assert scores['negative_count'] == int(np.sum(prediction < 0))


def test_group_counts_absent_categories_and_numeric_reproducibility():
    y, prediction = np.array([1., 3., 4.]), np.array([0., 2., 6.])
    groups = grouped_errors(y, prediction, [1, 1, 2], [1, 2, 3])
    assert [group['n'] for group in groups] == [2, 1, 0]
    assert groups[-1]['metrics'] is None and not groups[-1]['available']
    assert sum(group['n'] for group in groups) == len(y)
    # Reproductibilité limitée à un petit problème fictif : aucun nouvel entraînement réel.
    rng = np.random.default_rng(6701)
    X = rng.normal(size=(30, 3))
    target = X@np.array([1., -2., 3.])+2
    with threadpool_limits(limits=1):
        first = LinearRegressionScratch(.1, 2000, 1e-9).fit(X, target)
        second = LinearRegressionScratch(.1, 2000, 1e-9).fit(X, target)
    np.testing.assert_array_equal(first.coef_, second.coef_)
    assert first.intercept_ == second.intercept_ and first.loss_history_ == second.loss_history_
