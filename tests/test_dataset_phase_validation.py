"""Intégration hors ligne sur des copies temporaires des livrables validés.

Ces tests vérifient l'assemblage des contrôles existants, sans modifier les
fichiers UCI du projet ni développer un traitement d'apprentissage.
"""
import json
from pathlib import Path
import shutil

import pytest

from scripts import validate_dataset_phase as validator


@pytest.fixture
def project_copy(tmp_path):
    """Copier uniquement les entrées nécessaires, sans .venv ni dépôt Git."""
    root = Path(__file__).resolve().parents[1]
    extras = ['src/__init__.py', 'data/raw/.gitkeep', *['manim/smoke_tests/' + name for name in
              ['geometry_test.py', 'math_test.py', 'plot_test.py']]]
    for relative in [*validator.REQUIRED_FILES, *extras]:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / relative, destination)
    for directory in validator.EMPTY_DIRECTORIES:
        destination = tmp_path / directory / '.gitkeep'
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.touch()
    return tmp_path


def rewrite_json(root, relative, change):
    """Injecter une anomalie dans la copie du test, jamais dans le projet."""
    path = root / relative
    document = validator.strict_json_load(path)
    change(document)
    path.write_text(json.dumps(document, ensure_ascii=False, allow_nan=False), encoding='utf-8')


def failed(report, name):
    return any(c['name'] == name and c['status'] == 'FAIL' for c in report['checks'])


def test_coherent_deliverables(project_copy):
    report = validator.validate_phase(project_copy)
    assert report['technical_status'] == 'PASS'
    assert report['quality']['dimensions'] == {'hour.csv': [17379, 17], 'day.csv': [731, 16]}
    assert report['methodological_schedule']['boundaries_computed_here'] is False


def test_missing_required_file(project_copy):
    (project_copy / 'docs/data_conventions.md').unlink()
    report = validator.validate_phase(project_copy)
    assert report['technical_status'] == 'BLOCKED'
    assert failed(report, 'livrables')


def test_metadata_hash_pinned_independently(project_copy):
    rewrite_json(project_copy, 'data/raw/dataset_metadata.json',
                 lambda d: d.update(downloaded_at_utc='2000-01-01T00:00:00+00:00'))
    report = validator.validate_phase(project_copy)
    assert failed(report, 'sources_et_acquisition_1_1')
    assert report['technical_status'] == 'BLOCKED'


def test_dictionary_specification_contradiction(project_copy):
    rewrite_json(project_copy, 'config/feature_spec.json',
                 lambda d: d['feature_definitions']['temp'].update(documentation_status='CONFIRMED'))
    assert failed(validator.validate_phase(project_copy), 'features_contrat_anti_fuite_1_4')


def test_forbidden_feature(project_copy):
    rewrite_json(project_copy, 'config/feature_spec.json',
                 lambda d: d['baseline_features'].append('casual'))
    assert failed(validator.validate_phase(project_copy), 'features_contrat_anti_fuite_1_4')


def test_incoherent_split_policy(project_copy):
    rewrite_json(project_copy, 'config/feature_spec.json',
                 lambda d: d['split_policy'].update(shuffle=True, target_eda_scope='full_dataset'))
    assert failed(validator.validate_phase(project_copy), 'features_contrat_anti_fuite_1_4')


def test_strict_json_report_without_overwriting_sources(project_copy):
    report = validator.validate_phase(project_copy)
    target = project_copy / 'audit.json'
    validator.write_json_report(report, target)
    assert validator.strict_json_load(target) == report
    with pytest.raises(FileExistsError):
        validator.write_json_report(report, project_copy / 'data/raw/dataset_metadata.json')
    with pytest.raises(ValueError):
        validator.write_json_report({'invalid': float('nan')}, project_copy / 'invalid.json')
    assert not (project_copy / 'invalid.json').exists()


def test_documented_warning_vs_mandatory_failure(project_copy):
    valid = validator.validate_phase(project_copy)
    assert len(valid['warnings']) == 4
    assert valid['technical_status'] == 'PASS'
    path = project_copy / 'reports/missing_hours.csv'
    path.write_text('timestamp,dteday,hr\n', encoding='utf-8')
    invalid = validator.validate_phase(project_copy)
    assert failed(invalid, 'qualite_recalculee_1_2')
    assert invalid['technical_status'] == 'BLOCKED'


def test_all_inputs_preserved(project_copy):
    before = validator.file_snapshot(project_copy)
    report = validator.validate_phase(project_copy)
    assert report['technical_status'] == 'PASS'
    assert validator.file_snapshot(project_copy) == before == report['input_sha256']
