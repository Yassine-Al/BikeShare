"""Lectures vérifiées en mémoire ; exploration limitée à train, rapports figés."""
from pathlib import Path
import hashlib

import pandas as pd

from scripts.validate_data_dictionary import strict_json_load
from src.training import verify_hash
from application.services.inference import ROOT, ArtifactError


def file_fingerprint(names, root=ROOT):
    root = Path(root)
    try:
        return hashlib.sha256(b''.join(hashlib.sha256((root/name).read_bytes()).digest() for name in names)).hexdigest()
    except OSError as error:
        raise ArtifactError('A required data or report file is missing.') from error


def read_reports(root=ROOT):
    root = Path(root)
    try:
        registry = strict_json_load(root/'models/trained/model_registry.json')
        training = strict_json_load(verify_hash(root, registry['training_summary']))
        evaluation = strict_json_load(verify_hash(root, registry['evaluation_summary']))
        if training['selected_model'] != registry['principal_model'] or evaluation['selected_model_before_test'] != registry['principal_model']:
            raise ValueError('Report selection mismatch')
        for name, expected in evaluation['result_artifact_sha256'].items():
            verify_hash(root, {'path': name, 'sha256': expected})
        return {'training': training, 'evaluation': evaluation, 'registry': registry,
            'split': strict_json_load(root/'config/split_spec.json'),
            'dictionary': strict_json_load(root/'docs/data_dictionary.json')}
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ArtifactError('Reports are missing, inconsistent or modified. Restore the validated reports.') from error


def read_training_data(root=ROOT):
    root = Path(root)
    try:
        manifest = strict_json_load(root/'data/processed/manifest.json')
        verify_hash(root, {'path': 'config/split_spec.json', 'sha256': manifest['split_spec_sha256']})
        source = verify_hash(root, manifest['sources']['hour.csv'])
        n = manifest['partitions']['train']['observations']
        frame = pd.read_csv(source, nrows=n)
        split = strict_json_load(root/'config/split_spec.json')['partitions']['train']
        if (len(frame) != n or frame['dteday'].min() != split['start_date'] or frame['dteday'].max() != split['end_date']
                or frame['instant'].tolist() != list(range(1, n+1))):
            raise ValueError('Training partition mismatch')
        frame['dteday'] = pd.to_datetime(frame['dteday'])
        return frame
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise ArtifactError('The verified training data could not be loaded.') from error


def read_test_predictions(root=ROOT):
    root = Path(root)
    reports = read_reports(root)
    record = {'path': 'reports/model_test_predictions.csv',
        'sha256': reports['evaluation']['result_artifact_sha256']['reports/model_test_predictions.csv']}
    return pd.read_csv(verify_hash(root, record))


def filter_training(frame, start, end, seasons, hours, workingdays, weather):
    if pd.Timestamp(start) > pd.Timestamp(end):
        raise ValueError('Start date must be on or before end date.')
    mask = (frame['dteday'].between(pd.Timestamp(start), pd.Timestamp(end))
        & frame['season'].isin(seasons) & frame['hr'].between(hours[0], hours[1])
        & frame['workingday'].isin(workingdays) & frame['weathersit'].isin(weather))
    return frame.loc[mask].copy()
