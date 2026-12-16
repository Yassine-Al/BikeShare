"""Contrôler les artefacts existants et les prédictions archivées, sans fit ni campagne test."""
from datetime import datetime
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from application.services.data import read_reports, read_training_data, read_test_predictions
from application.services.inference import ModelService
from scripts.validate_dataset_phase import EXPECTED_SHA256
from scripts.validate_data_dictionary import strict_json_load
from src.metrics import regression_metrics
from src.preprocessing import BikeSharePreprocessor, SOURCE_FEATURES
from src.training import load_selection, sha256, verify_hash


def audit_scientific_consistency(root=ROOT):
    root = Path(root).resolve()
    for name, expected in EXPECTED_SHA256.items():
        assert sha256(root/'data/raw'/name) == expected, name
    reports = read_reports(root)
    selection = load_selection(root)
    training, evaluation, split = reports['training'], reports['evaluation'], reports['split']
    manifest = strict_json_load(root/'data/processed/manifest.json')
    train = read_training_data(root)
    assert len(train) == 12163 and split['total_observations'] == 17379
    assert not split['shuffle'] and not split['same_date_shared']
    partitions = split['partitions']
    assert partitions['train']['end_date'] < partitions['validation']['start_date']
    assert partitions['validation']['end_date'] < partitions['test']['start_date']
    assert sum(part['observations'] for part in partitions.values()) == 17379
    assert not {'casual', 'registered', 'cnt'}.intersection(SOURCE_FEATURES)
    for partition in manifest['partitions'].values():
        verify_hash(root, partition['y'])
        verify_hash(root, partition['context'])
    preprocessing = {}
    for variant in ['V1', 'V2']:
        definition = manifest['representations'][variant]
        processor = BikeSharePreprocessor.load(verify_hash(root, definition['preprocessor']))
        state = processor.to_dict()
        assert state['fitted_samples'] == len(train) and definition['fit_partition'] == 'train'
        assert state['source_features'] == SOURCE_FEATURES and not state['intercept_in_X']
        assert state['feature_names'] == definition['feature_names']
        registered = reports['registry']['models'][variant]['metrics']
        assert registered['train'] == training['comparisons'][variant]['train']
        assert registered['validation'] == training['comparisons'][variant]['validation']
        assert registered['test'] == evaluation['comparisons'][variant]
        for field, learned in state['numeric'].items():
            values = train[field].to_numpy(dtype=float)
            assert np.isclose(learned['mean'], values.mean(), rtol=0, atol=1e-12)
            assert np.isclose(learned['scale'], values.std(ddof=0), rtol=0, atol=1e-12)
            assert learned['minimum'] == values.min() and learned['maximum'] == values.max()
        for field, categories in state['categories'].items():
            expected = {str(int(value)): int(count) for value, count in train[field].value_counts().items()}
            assert categories['counts'] == expected
        selected = training['variants'][variant]
        model = ModelService(root)._model if variant == 'V2' else None
        if model is not None:
            assert model.n_features_in_ == 56 and type(model).__name__ == 'LinearRegressionScratch'
        preprocessing[variant] = {'fitted_samples': state['fitted_samples'], 'features': len(state['feature_names']),
            'parameters': len(state['feature_names'])+1, 'iterations': selected['selected_training']['iterations'],
            'final_train_mse': selected['selected_training']['final_cost']}
    assert training['selected_model'] == selection['selected_model'] == evaluation['selected_model_before_test'] == 'V2'
    assert not training['test_targets_loaded'] and not training['refit_train_validation']
    assert not evaluation['selection_changed_after_test'] and evaluation['no_refit_after_selection']
    assert datetime.fromisoformat(evaluation['selection_locked_at_utc']) < datetime.fromisoformat(evaluation['test_load_started_at_utc'])
    receipt = strict_json_load(root/'models/trained/evaluation_receipt.json')
    assert receipt['campaign_id'] == evaluation['campaign_id']
    assert receipt['selection_manifest_sha256'] == evaluation['selection_manifest_sha256']
    assert datetime.fromisoformat(receipt['created_before_test_load_utc']) <= datetime.fromisoformat(evaluation['test_load_started_at_utc'])
    assert training['comparisons']['V2']['validation']['raw']['mae'] < training['comparisons']['V1']['validation']['raw']['mae']
    assert selection['application_policy'] == evaluation['application_policy'] == 'non_negative'
    archived = read_test_predictions(root)
    assert len(archived) == evaluation['test_n'] == 2600
    checked_metrics = {}
    for name in ['Mean Baseline', 'V1', 'V2', 'sklearn_V1', 'sklearn_V2']:
        raw = archived['prediction_'+name.replace(' ', '_')].to_numpy()
        checked_metrics[name] = {}
        for policy, prediction in [('raw', raw), ('non_negative', np.maximum(0, raw))]:
            metrics = regression_metrics(archived.cnt.to_numpy(), prediction)
            for metric, value in metrics.items():
                assert np.isclose(value, evaluation['comparisons'][name][policy][metric], rtol=1e-12, atol=1e-10)
            checked_metrics[name][policy] = metrics
    service = ModelService(root)
    example = training['variants']['V2']['raw_train_observation']
    prediction = service.predict(pd.DataFrame([example], columns=SOURCE_FEATURES))
    assert prediction.prediction_raw[0] == training['variants']['V2']['raw_train_observation_prediction']
    return {'status': 'PASS', 'scope': 'artifact_and_archived_prediction_consistency_only',
        'new_training': False, 'new_test_evaluation_campaign': False, 'source_files_checked': len(EXPECTED_SHA256),
        'registry_metrics_match_reports': True, 'selection_locked_before_test': True,
        'split': partitions, 'preprocessing': preprocessing, 'metrics_from_archived_predictions': checked_metrics,
        'prediction_example': {'inputs': example, 'raw': float(prediction.prediction_raw[0]),
            'nonnegative': float(prediction.prediction_nonnegative[0]), 'display': int(prediction.display_count[0])},
        'selection_manifest_sha256': sha256(root/'models/trained/selection_manifest.json')}


if __name__ == '__main__':
    print(json.dumps(audit_scientific_consistency(), indent=2, ensure_ascii=False))
