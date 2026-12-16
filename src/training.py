"""Chargement vérifié, expériences train/validation et verrouillage avant test."""
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from time import perf_counter
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from threadpoolctl import threadpool_limits

from scripts.validate_data_dictionary import strict_json_load
from src.linear_regression import LinearRegressionScratch
from src.metrics import regression_metrics
from src.preprocessing import BikeSharePreprocessor, SOURCE_FEATURES, json_bytes, write_reproducible

VARIANTS = ('V1', 'V2')
EXPECTED_ROWS = {'train': 12163, 'validation': 2616, 'test': 2600}
EXPECTED_FEATURES = {'V1': 11, 'V2': 56}
TRAINING_POLICY = {'rate_factors': [.5, 1., 1.5], 'max_iterations': 30000,
    'gradient_tolerance': .001, 'divergence_factor': 1e12,
    'selection_metric': 'validation.raw.mae', 'mae_tie_tolerance': 1e-9,
    'test_temporal_window': {'start': '2012-09-13', 'end': '2012-09-19'},
    'demand_threshold_policy': 'train_cnt_quantiles_25_75',
    'output_policies_reported': ['raw', 'non_negative']}


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def safe_path(root, relative):
    candidate = (Path(root)/relative).resolve()
    if not candidate.is_relative_to(Path(root).resolve()):
        raise ValueError('Chemin hors de la racine du projet')
    return candidate


def verify_hash(root, record):
    path = safe_path(root, record['path'])
    if sha256(path) != record['sha256']:
        raise ValueError(f'Empreinte invalide : {record["path"]}')
    return path


@dataclass
class Partition:
    X: dict
    y: np.ndarray
    rows: pd.DataFrame
    source: pd.DataFrame


class PreparedArtifacts:
    """Aucun np.load(test) autorisé avant un manifeste de sélection valide."""

    def __init__(self, root):
        self.root = Path(root).resolve()
        self.manifest = strict_json_load(self.root/'data/processed/manifest.json')
        previous = strict_json_load(self.root/'reports/preprocessing_summary.json')['manifest']
        if self.manifest != previous:
            raise ValueError('Le manifeste préparé diffère du rapport validé')
        for entry in self.manifest['sources'].values():
            verify_hash(self.root, entry)
        for filename, key in [('split_spec.json', 'split_spec_sha256'), ('feature_spec.json', 'feature_spec_sha256')]:
            verify_hash(self.root, {'path': 'config/'+filename, 'sha256': self.manifest[key]})
        self.split = strict_json_load(self.root/'config/split_spec.json')
        self.processors = {}
        for variant in VARIANTS:
            info = self.manifest['representations'][variant]
            processor = BikeSharePreprocessor.load(verify_hash(self.root, info['preprocessor']))
            if (processor.get_feature_names() != info['feature_names'] or info['n_features'] != EXPECTED_FEATURES[variant]
                    or info['fit_partition'] != 'train' or info['fitted_samples'] != EXPECTED_ROWS['train']
                    or info['intercept_in_X'] is not False or info['source_features'] != SOURCE_FEATURES):
                raise ValueError('Contrat modèle/préprocesseur incompatible')
            self.processors[variant] = processor
        if any(self.manifest['partitions'][name]['observations'] != count for name, count in EXPECTED_ROWS.items()):
            raise ValueError('Effectifs de partitions inattendus')
        dates = [self.split['partitions'][name] for name in EXPECTED_ROWS]
        if not dates[0]['end_date'] < dates[1]['start_date'] <= dates[1]['end_date'] < dates[2]['start_date']:
            raise ValueError('Frontières chronologiques incompatibles')

    def load(self, partition):
        if partition not in EXPECTED_ROWS:
            raise ValueError('Partition inconnue')
        if partition == 'test':
            load_selection(self.root)  # Vérifié AVANT tout accès aux valeurs test.
        record = self.manifest['partitions'][partition]
        rows_document = strict_json_load(verify_hash(self.root, record['context']))
        rows = pd.DataFrame(rows_document['rows'])
        count = EXPECTED_ROWS[partition]
        start = sum(EXPECTED_ROWS[name] for name in EXPECTED_ROWS if list(EXPECTED_ROWS).index(name) < list(EXPECTED_ROWS).index(partition))
        expected_positions = np.arange(start, start+count)
        if (len(rows) != count or rows_document['partition'] != partition
                or not np.array_equal(rows['source_row_index'], expected_positions)
                or not np.array_equal(rows['instant'], expected_positions+1)
                or not rows['timestamp'].is_unique or not rows['timestamp'].is_monotonic_increasing):
            raise ValueError('Alignement des contextes invalide')
        # nrows arrête la lecture avant les lignes test pendant les expérimentations.
        columns = ['instant', 'dteday', *SOURCE_FEATURES, 'cnt']
        source = pd.read_csv(self.root/'data/raw/hour.csv', usecols=columns, nrows=start+count).iloc[start:].reset_index(drop=True)
        timestamps = source['dteday']+'T'+source['hr'].astype(str).str.zfill(2)+':00:00'
        boundary = self.split['partitions'][partition]
        if (source['dteday'].min() != boundary['start_date'] or source['dteday'].max() != boundary['end_date']
                or not np.array_equal(timestamps, rows['timestamp'])
                or not np.array_equal(source['instant'], rows['instant'])
                or not np.array_equal(source['hr'], rows['hr'])
                or not np.array_equal(source['dteday'], rows['dteday'])):
            raise ValueError('Dates, heures ou ordre source incompatibles')
        target = np.load(verify_hash(self.root, record['y']), allow_pickle=False)
        if target.dtype != np.dtype('int64') or target.shape != (count,) or not np.isfinite(target).all():
            raise ValueError('Cible incompatible')
        if not np.array_equal(target, source['cnt']):
            raise ValueError('Cible désalignée de la source')
        matrices = {}
        for variant in VARIANTS:
            entry = record['matrices'][variant]
            matrix = np.load(verify_hash(self.root, entry), allow_pickle=False)
            expected_shape = (count, EXPECTED_FEATURES[variant])
            if (matrix.shape != expected_shape or list(matrix.shape) != entry['shape']
                    or matrix.dtype != np.dtype('float64') or not np.isfinite(matrix).all()):
                raise ValueError('Matrice incompatible')
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)  # Supports rares déjà documentés.
                rebuilt = self.processors[variant].transform(source.loc[:, SOURCE_FEATURES])
            if not np.array_equal(matrix, rebuilt):
                raise ValueError('Matrice, préprocesseur ou ordre des features incohérent')
            matrix.setflags(write=False)
            matrices[variant] = matrix
        target.setflags(write=False)
        return Partition(matrices, target, rows, source)


def load_selection(root):
    root = Path(root)
    path = root/'models/trained/selection_manifest.json'
    if not path.is_file():
        raise ValueError('Test interdit : sélection non verrouillée')
    manifest = strict_json_load(path)
    seal = manifest.get('integrity_sha256')
    payload = {key: value for key, value in manifest.items() if key != 'integrity_sha256'}
    if seal != hashlib.sha256(json_bytes(payload)).hexdigest():
        raise ValueError('Intégrité du manifeste de sélection invalide')
    if (manifest.get('status') != 'LOCKED_BEFORE_TEST' or manifest.get('test_targets_loaded') is not False
            or manifest.get('refit_train_validation') is not False or manifest.get('selected_model') not in VARIANTS
            or manifest.get('report_models') != ['Mean Baseline', 'V1', 'V2', 'sklearn_V1', 'sklearn_V2']
            or manifest.get('reported_output_policies') != ['raw', 'non_negative']):
        raise ValueError('Manifeste de sélection incomplet ou invalide')
    for name, expected in manifest['locked_files'].items():
        verify_hash(root, {'path': name, 'sha256': expected})
    for variant in VARIANTS:
        info = manifest['models'][variant]
        model = LinearRegressionScratch.load(verify_hash(root, info['artifact']))
        processor = BikeSharePreprocessor.load(verify_hash(root, info['preprocessor']))
        if model.feature_names_ != info['feature_names'] or processor.get_feature_names() != info['feature_names']:
            raise ValueError('Ordre des features verrouillées incompatible')
        if model.get_params() != info['hyperparameters']:
            raise ValueError('Hyperparamètres verrouillés incompatibles')
    return manifest


def conditioning(X):
    augmented = np.column_stack([X, np.ones(len(X))])
    hessian = (2./len(X))*(augmented.T@augmented)
    eigenvalues = np.linalg.eigvalsh(hessian)
    if eigenvalues[0] <= 0:
        raise ValueError('Hessienne non définie positive ; diagnostic à examiner')
    return {'lambda_min': float(eigenvalues[0]), 'L': float(eigenvalues[-1]),
        'hessian_condition_number': float(eigenvalues[-1]/eigenvalues[0]),
        'augmented_matrix_condition_number': float(np.sqrt(eigenvalues[-1]/eigenvalues[0])),
        'rank_with_bias': int(np.linalg.matrix_rank(augmented)), 'stable_alpha_upper_bound_exclusive': float(2/eigenvalues[-1])}


def prediction_metrics(y, raw):
    return {'raw': regression_metrics(y, raw), 'non_negative': regression_metrics(y, np.maximum(0, raw)),
        'negative_count': int(np.sum(raw < 0)), 'n': len(y)}


def select_variant(validation, tolerance=1e-9):
    if set(validation) != set(VARIANTS) or not np.isfinite(list(validation.values())).all():
        raise ValueError('MAE validation V1/V2 finies requises')
    return 'V1' if validation['V1'] <= validation['V2']+tolerance else 'V2'


def relative_improvement(reference, candidate):
    if reference <= 0:
        return None
    return float(100*(reference-candidate)/reference)


def run_training(root):
    """Exécuter une fois ; une relance valide les résultats verrouillés sans refit."""
    root = Path(root).resolve()
    if (root/'models/trained/selection_manifest.json').exists():
        load_selection(root)
        return strict_json_load(root/'reports/training_summary.json')
    artifacts = PreparedArtifacts(root)
    train, validation = artifacts.load('train'), artifacts.load('validation')
    trained = root/'models/trained'
    trained.mkdir(parents=True, exist_ok=True)
    summary = {'schema_version': '1.0', 'phase': 6, 'started_at_utc': utc_now(),
        'data_scope': ['train', 'validation'], 'test_targets_loaded': False, 'refit_train_validation': False,
        'policy': TRAINING_POLICY, 'variants': {}, 'comparisons': {}, 'artifacts': {},
        'numerical_execution': {'blas_threads': 1, 'initialization': 'zeros', 'primary_algorithm': 'LinearRegressionScratch.batch_gradient_descent'}}
    started = perf_counter()
    baseline_mean = float(train.y.mean())
    baseline_seconds = perf_counter()-started
    baseline = {'kind': 'training_mean', 'mean': baseline_mean, 'fitted_samples': len(train.y)}
    write_reproducible(trained/'mean_baseline.json', json_bytes(baseline))
    summary['comparisons']['Mean Baseline'] = {'n_features': 0, 'training_seconds': baseline_seconds, 'iterations': 0,
        'converged': None, 'train': prediction_metrics(train.y, np.full(len(train.y), baseline_mean)),
        'validation': prediction_metrics(validation.y, np.full(len(validation.y), baseline_mean))}
    with threadpool_limits(limits=1):
        for variant in VARIANTS:
            X, y = train.X[variant], train.y
            diagnostic = conditioning(X)
            trials = []
            candidates = []
            for factor in TRAINING_POLICY['rate_factors']:
                alpha = factor/diagnostic['L']
                model = LinearRegressionScratch(alpha, TRAINING_POLICY['max_iterations'], TRAINING_POLICY['gradient_tolerance'])
                started = perf_counter()
                model.fit(X, y, feature_names=artifacts.manifest['representations'][variant]['feature_names'])
                elapsed = perf_counter()-started
                assert model.loss_history_[-1] == model.compute_loss(X, y)
                trials.append({'factor_over_L': factor, 'hyperparameters': model.get_params(), 'iterations': model.n_iter_,
                    'initial_cost': model.loss_history_[0], 'final_cost': model.loss_history_[-1],
                    'loss_history': model.loss_history_, 'final_gradient_norm': model.gradient_norm_,
                    'converged': model.converged_, 'stop_reason': model.stop_reason_, 'training_seconds': elapsed})
                candidates.append(model)
                print(f'{variant} alpha={alpha:.6g} factor={factor} n={model.n_iter_} J={model.loss_history_[-1]:.6f} gradient={model.gradient_norm_:.6g} {model.stop_reason_} {elapsed:.2f}s', flush=True)
            # Pas de score validation pour choisir le taux : convergence, puis coût train.
            converged = [i for i, row in enumerate(trials) if row['converged']]
            selected_index = min(converged, key=lambda i: trials[i]['iterations']) if converged else min(range(len(trials)), key=lambda i: trials[i]['final_cost'])
            model = candidates[selected_index]
            model.save(trained/f'{variant.lower()}.json')
            restored = LinearRegressionScratch.load(trained/f'{variant.lower()}.json')
            reload_exact = all(np.array_equal(restored.predict(part.X[variant]), model.predict(part.X[variant])) for part in [train, validation])
            assert reload_exact
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)
                first_X = artifacts.processors[variant].transform(train.source.loc[:0, SOURCE_FEATURES])
            np.testing.assert_array_equal(first_X, X[:1])
            assert restored.predict(first_X)[0] == model.predict(X[:1])[0]
            start = perf_counter()
            reference = LinearRegression().fit(X, y)
            reference_seconds = perf_counter()-start
            reference_record = {'kind': 'sklearn_numerical_reference_only', 'variant': variant,
                'weights': reference.coef_.tolist(), 'bias': float(reference.intercept_),
                'feature_names': model.feature_names_, 'fitted_samples': len(y)}
            write_reproducible(trained/f'sklearn_{variant.lower()}.json', json_bytes(reference_record))
            scratch_scores = {name: prediction_metrics(part.y, model.predict(part.X[variant])) for name, part in [('train', train), ('validation', validation)]}
            ref_scores = {name: prediction_metrics(part.y, reference.predict(part.X[variant])) for name, part in [('train', train), ('validation', validation)]}
            summary['variants'][variant] = {'conditioning_train_only': diagnostic, 'trials': trials,
                'selected_trial_index': selected_index, 'rate_selection': 'fewest_iterations_if_converged_else_lowest_training_MSE',
                'hyperparameters': model.get_params(), 'coefficients': model.coef_.tolist(), 'bias': model.intercept_,
                'feature_names': model.feature_names_, 'selected_training': {key: value for key, value in trials[selected_index].items() if key != 'loss_history'},
                'reload_predictions_exact_train_validation': reload_exact,
                'raw_train_observation': train.source.loc[[0], SOURCE_FEATURES].to_dict('records')[0],
                'raw_train_observation_prediction': float(restored.predict(first_X)[0]),
                'sklearn_training_mse_gap': scratch_scores['train']['raw']['mse']-ref_scores['train']['raw']['mse'],
                'sklearn_train_max_prediction_difference': float(np.max(np.abs(model.predict(X)-reference.predict(X)))),
                'sklearn_max_parameter_difference': float(np.max(np.abs(np.r_[model.coef_, model.intercept_]-np.r_[reference.coef_, reference.intercept_])))}
            summary['comparisons'][variant] = {'n_features': X.shape[1], 'training_seconds': trials[selected_index]['training_seconds'],
                'iterations': model.n_iter_, 'converged': model.converged_, **scratch_scores}
            summary['comparisons'][f'sklearn_{variant}'] = {'n_features': X.shape[1], 'training_seconds': reference_seconds,
                'iterations': None, 'converged': None, **ref_scores}
    selected = select_variant({v: summary['comparisons'][v]['validation']['raw']['mae'] for v in VARIANTS})
    summary['selected_model'] = selected
    summary['application_policy'] = 'non_negative'
    summary['policy_decision'] = 'Non-negative counts; validation MAE clipping does not exceed raw MAE; metrics never rounded.'
    assert summary['comparisons'][selected]['validation']['non_negative']['mae'] <= summary['comparisons'][selected]['validation']['raw']['mae']+1e-9
    summary['demand_thresholds_train_only'] = np.quantile(train.y, [.25, .75]).tolist()
    for path in sorted(trained.glob('*.json')):
        summary['artifacts'][path.relative_to(root).as_posix()] = sha256(path)
    summary['finished_at_utc'] = utc_now()
    write_reproducible(root/'reports/training_summary.json', json_bytes(summary))
    locked = {name: sha256(root/name) for name in ['data/processed/manifest.json', 'config/split_spec.json',
        'config/feature_spec.json', 'src/linear_regression.py', 'src/metrics.py', 'src/training.py', 'src/evaluation.py',
        'reports/training_summary.json', *summary['artifacts']]}
    for info in artifacts.manifest['representations'].values():
        locked[info['preprocessor']['path']] = info['preprocessor']['sha256']
    for partition in artifacts.manifest['partitions'].values():
        for entry in [partition['y'], partition['context'], *partition['matrices'].values()]:
            locked[entry['path']] = entry['sha256']
    manifest = {'schema_version': '1.0', 'status': 'LOCKED_BEFORE_TEST', 'locked_at_utc': utc_now(),
        'test_targets_loaded': False, 'refit_train_validation': False, 'selected_model': selected,
        'selection_criterion': TRAINING_POLICY['selection_metric'], 'mae_tie_tolerance': TRAINING_POLICY['mae_tie_tolerance'],
        'validation_scores': {v: summary['comparisons'][v]['validation'] for v in VARIANTS},
        'application_policy': 'non_negative', 'display_policy': 'max(0,raw), optional floor(value+0.5); never rounded for metrics',
        'reported_output_policies': ['raw', 'non_negative'],
        'report_models': ['Mean Baseline', 'V1', 'V2', 'sklearn_V1', 'sklearn_V2'],
        'temporal_window_fixed_before_test': TRAINING_POLICY['test_temporal_window'],
        'demand_thresholds_train_only': summary['demand_thresholds_train_only'], 'locked_files': locked,
        'models': {v: {'artifact': {'path': f'models/trained/{v.lower()}.json', 'sha256': sha256(trained/f'{v.lower()}.json')},
            'preprocessor': artifacts.manifest['representations'][v]['preprocessor'],
            'feature_names': summary['variants'][v]['feature_names'], 'hyperparameters': summary['variants'][v]['hyperparameters']} for v in VARIANTS}}
    manifest['integrity_sha256'] = hashlib.sha256(json_bytes(manifest)).hexdigest()
    write_reproducible(trained/'selection_manifest.json', json_bytes(manifest))
    load_selection(root)
    return summary
