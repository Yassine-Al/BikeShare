"""Audit permanent des sources/livrables de phase 1, en lecture seule.

Les contrôles métier restent dans leurs validateurs d'origine. Ce point d'entrée
compare leurs résultats, sans réécrire les rapports historiques ni découper X/Y.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from scripts.download_dataset import inspect_archive
from scripts.validate_data_dictionary import strict_json_load, validate_dictionary
from scripts.validate_feature_spec import GROUPS, validate_feature_spec
from src.data_inspection import audit_dataset, sha256_file, verify_sources

# Références immuables validées à l'acquisition, jamais réestimées pour réussir.
EXPECTED_SHA256 = {
    'bike-sharing-dataset.zip': 'b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401',
    'hour.csv': 'e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f',
    'day.csv': 'a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be',
    'Readme.txt': 'b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175',
    'dataset_metadata.json': 'bc93dfb69b3df4159bc057baaa59d041fafc6ce50448b73c78b832a480f6ee25',
}
REQUIRED_FILES = [
    'AGENTS.md', 'README.md', 'requirements.txt', 'requirements-lock.txt',
    '.gitignore', '.gitattributes', 'manim.cfg',
    *['data/raw/' + name for name in EXPECTED_SHA256],
    *['docs/' + name for name in (
        'dataset.md', 'data_dictionary.md', 'data_dictionary.json',
        'data_conventions.md', 'feature_selection.md', 'prediction_contract.md',
        'environment.md', 'quickstart.md')],
    'config/feature_spec.json', 'src/data_inspection.py',
    *['reports/' + name for name in (
        'phase_0_validation.json', 'data_quality_report.json',
        'data_quality_report.md', 'missing_hours.csv')],
    *['scripts/' + name for name in (
        'download_dataset.py', 'inspect_dataset.py', 'validate_data_dictionary.py',
        'validate_feature_spec.py', 'validate_dataset_phase.py')],
    *['tests/' + name for name in (
        'test_environment.py', 'test_manim_environment.py', 'test_download_dataset.py',
        'test_data_inspection.py', 'test_data_dictionary.py', 'test_feature_spec.py',
        'test_dataset_phase_validation.py')],
]
EMPTY_DIRECTORIES = [
    'data/processed', 'notebooks', 'models', 'application/assets',
    'application/components', 'application/pages', 'reports/figures',
    'presentation', 'video',
]


def file_snapshot(root: Path) -> dict[str, str]:
    """Photographier les entrées existantes ; aucun résultat n'est généré ici."""
    return {name: sha256_file(root / name) for name in REQUIRED_FILES
            if (root / name).is_file()}


def validate_documentation(root: Path, dictionary: dict, spec: dict) -> list[str]:
    """Contrôler les tables structurées et la présence des réserves documentaires.

Ce contrôle ne remplace pas une relecture humaine du sens de la prose.
"""
    errors = []
    feature_text = (root / 'docs/feature_selection.md').read_text(encoding='utf-8')
    contract_text = (root / 'docs/prediction_contract.md').read_text(encoding='utf-8')
    dictionary_text = (root / 'docs/data_dictionary.md').read_text(encoding='utf-8')
    conventions = (root / 'docs/data_conventions.md').read_text(encoding='utf-8')
    for group, names in GROUPS.items():
        for name in names:
            if f'| {name} | {group} |' not in feature_text:
                errors.append(f'Table de décision Markdown divergente : {name}')
    if '| cnt | target |' not in feature_text:
        errors.append('Cible absente du tableau Markdown')
    for position, field in enumerate(spec['input_contract']['fields'], 1):
        rows = [line.split('|')[1:-1] for line in contract_text.splitlines()
                if line.startswith(f'| {position} |')]
        if len(rows) != 1:
            errors.append(f'Entrée Markdown absente ou dupliquée : {position}')
            continue
        cells = [cell.strip() for cell in rows[0]]
        if (len(cells) != 6 or cells[1] != field['name']
                or json.loads(cells[3]) != field['domain']
                or json.loads(cells[4]) != field['observed_domain']
                or json.loads(cells[5]) != field['unit']):
            errors.append(f'Contrat Markdown divergent : {field["name"]}')
    for name, definition in spec['output_contract']['fields'].items():
        rows = [line.split('|')[2].strip() for line in contract_text.splitlines()
                if line.startswith(f'| {name} |')]
        if len(rows) != 1 or json.loads(rows[0]) != definition:
            errors.append(f'Sortie Markdown divergente : {name}')
    scalar_fields = {
        'Nom original': 'name', 'Nom français': 'label_fr', 'Nom anglais': 'label_en',
        'Description française': 'description_fr', 'Description anglaise': 'description_en',
        'Catégorie fonctionnelle': 'category', 'Type informatique observé': 'storage_type',
        'Nature statistique et sémantique': 'semantic_type',
        'Domaine documenté': 'documented_domain', 'Valeurs distinctes': 'distinct_count',
        'Statut documentaire': 'documentation_status',
    }
    json_fields = {
        'Domaine observé (horaire)': 'observed_domain',
        'Unités originale et dans le dataset': 'unit',
        'Exemple réel identifié par instant': 'example', 'Risque de fuite': 'leakage_risk',
        'Relations sémantiques, sans causalité prouvée': 'related_variables',
        'Sources consultées': 'sources', 'Nature des preuves': 'evidence',
    }
    sections = re.split(r'^### ', dictionary_text, flags=re.MULTILINE)[1:]
    for variable in dictionary['variables']:
        matches = [section for section in sections if section.startswith(variable['name'] + ' — ')]
        if len(matches) != 1:
            errors.append(f'Fiche Markdown absente ou dupliquée : {variable["name"]}')
            continue
        cells = {parts[1].strip(): parts[2].strip().replace('\\|', '|')
                 for line in matches[0].splitlines() if line.startswith('| ')
                 and len(parts := re.split(r'(?<!\\)\|', line)) == 4}
        for label, key in scalar_fields.items():
            if cells.get(label) != str(variable[key]):
                errors.append(f'Dictionnaire Markdown divergent : {variable["name"]}/{key}')
        for label, key in json_fields.items():
            if label not in cells or json.loads(cells[label]) != variable[key]:
                errors.append(f'Dictionnaire Markdown divergent : {variable["name"]}/{key}')
        codes = cells.get('Codes')
        if (variable['encoding'] is not None
                and (codes is None or json.loads(codes) != variable['encoding'])):
            errors.append(f'Codes Markdown divergents : {variable["name"]}')
    for marker in ['UNRESOLVED', 'EMPIRICALLY_SUPPORTED', '165', '67', '100', 'DST']:
        if marker not in dictionary_text or marker not in conventions:
            errors.append(f'Convention documentaire absente : {marker}')
    for marker in ['historical_observed', 'future_forecast', 'manual_scenario']:
        if marker not in contract_text:
            errors.append(f'Mode météo absent : {marker}')
    for marker in ['## Calendrier méthodologique après la phase 1',
                   'sans utiliser les valeurs de cnt', 'phase 3',
                   'configuration reproductible', 'fuite indirecte']:
        if marker not in feature_text:
            errors.append(f'Préparation méthodologique absente : {marker}')
    return errors


def validate_phase(project_root: Path, historical_scope: bool = False) -> dict:
    """Recalculer et comparer les livrables ; les avertissements ne bloquent pas."""
    root = Path(project_root).resolve()
    before = file_snapshot(root)
    report = {
        'step': '1.5', 'validated_at_utc': datetime.now(timezone.utc).isoformat(),
        'technical_status': 'BLOCKED', 'checks': [], 'warnings': [],
        'tests': {'status': 'NOT_RUN_BY_THIS_COMMAND'},
        'dependencies': {'status': 'NOT_RUN_BY_THIS_COMMAND'},
        'scope': 'Périmètre historique 1.5' if historical_scope else 'Intégrité permanente ; avancement des phases autorisé',
        'historical_scope_checked': historical_scope,
    }

    def check(name: str, action) -> None:
        try:
            errors = action()
            report['checks'].append({'name': name, 'status': 'FAIL' if errors else 'PASS',
                                     'errors': errors})
        except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
            # Ne pas enregistrer de chemin absolu personnel dans le rapport.
            message = str(error).replace(str(root), '.')
            report['checks'].append({'name': name, 'status': 'FAIL', 'errors': [message]})

    missing = [name for name in REQUIRED_FILES if not (root / name).is_file()]
    check('livrables', lambda: [f'Fichier obligatoire absent : {name}' for name in missing])
    if missing:
        return report

    def integrity():
        inventory = verify_sources(root)  # Métadonnées, CRC et octets extraits.
        report['source_inventory'] = inventory
        members = inspect_archive(root / 'data/raw/bike-sharing-dataset.zip')
        metadata = strict_json_load(root / 'data/raw/dataset_metadata.json')
        errors = [f'SHA-256 différent de la référence : {name}' for name, expected
                  in EXPECTED_SHA256.items() if inventory[name]['sha256'] != expected]
        if sorted(members) != sorted(metadata['archive_members']):
            errors.append('Membres ZIP différents des métadonnées')
        if (metadata['license']['identifier'] != 'CC-BY-4.0'
                or metadata['authors'] != ['Hadi Fanaee-T', 'João Gama']
                or metadata['doi'] != '10.24432/C5W894'):
            errors.append('Licence ou attribution incohérente')
        report['dataset'] = {key: metadata[key] for key in
                             ['dataset_name', 'uci_id', 'authors', 'doi', 'license']}
        return errors

    check('sources_et_acquisition_1_1', integrity)
    recomputed = None

    def quality():
        nonlocal recomputed
        recomputed = audit_dataset(root)  # Aucun appel à write_reports.
        previous = strict_json_load(root / 'reports/data_quality_report.json')
        keys = ['technical_status', 'data_quality_status', 'source_integrity', 'files',
                'hourly_preview', 'hourly_daily_comparison', 'findings',
                'severity_counts', 'documentation', 'scope']
        errors = [f'Résultat de qualité divergent : {key}' for key in keys
                  if recomputed[key] != previous[key]]
        metadata = strict_json_load(root / 'data/raw/dataset_metadata.json')
        for filename, expected_shape in [('hour.csv', (17379, 17)), ('day.csv', (731, 16))]:
            details = recomputed['files'][filename]
            if (details['rows'], details['column_count']) != expected_shape:
                errors.append(f'Dimensions incorrectes : {filename}')
            recorded = metadata['files'][filename]
            if (details['rows'] != recorded['observations']
                    or details['column_count'] != recorded['column_count']
                    or details['columns'] != recorded['columns']):
                errors.append(f'Métadonnées CSV divergentes : {filename}')
        with (root / 'reports/missing_hours.csv').open(encoding='utf-8', newline='') as source:
            rows = list(csv.DictReader(source))
        absent = recomputed['files']['hour.csv']['temporal']['missing_timestamps']
        expected = [{'timestamp': value.replace('T', ' '), 'dteday': value[:10],
                     'hr': str(int(value[11:13]))} for value in absent]
        if rows != expected or len(rows) != 165:
            errors.append('Liste exacte des 165 timestamps absents divergente')
        if recomputed['severity_counts'] != {'INFO': 2, 'WARNING': 4, 'ERROR': 0, 'CRITICAL': 0}:
            errors.append('Niveaux de qualité inattendus')
        report['warnings'] = [f for f in recomputed['findings'] if f['severity'] == 'WARNING']
        report['quality'] = {
            'status': recomputed['data_quality_status'], 'comparison': 'RECOMPUTED_IN_MEMORY',
            'severity_counts': recomputed['severity_counts'],
            'dimensions': {name: [v['rows'], v['column_count']] for name, v in recomputed['files'].items()},
            'temporal': {k: v for k, v in recomputed['files']['hour.csv']['temporal'].items()
                         if k not in ['missing_timestamps', 'day_counts']},
            'hourly_daily_comparison': recomputed['hourly_daily_comparison'],
            'relations': {name: v['relations'] for name, v in recomputed['files'].items()},
        }
        return errors

    check('qualite_recalculee_1_2', quality)
    dictionary = strict_json_load(root / 'docs/data_dictionary.json')
    spec = strict_json_load(root / 'config/feature_spec.json')
    hourly = pd.read_csv(root / 'data/raw/hour.csv')
    check('dictionnaire_1_3', lambda: validate_dictionary(dictionary, hourly))
    check('features_contrat_anti_fuite_1_4',
          lambda: validate_feature_spec(spec, dictionary, list(hourly.columns)))
    check('coherence_documentaire', lambda: validate_documentation(root, dictionary, spec))

    def conventions():
        errors = []
        variables = {v['name']: v for v in dictionary['variables']}
        for name in ['temp', 'atemp', 'windspeed']:
            if variables[name]['documentation_status'] != 'UNRESOLVED':
                errors.append(f'Ambiguïté transformée en certitude : {name}')
        if dictionary['normalization']['windspeed']['physical_unit'] is not None:
            errors.append('Unité physique du vent inventée')
        if dictionary['time_zone_convention']['timezone'] is not None:
            errors.append('Fuseau inventé')
        if dictionary['calendar_codes']['weekday']['0'] != 'dimanche':
            errors.append('Dimanche doit être codé 0')
        if dictionary['calendar_codes']['yr'] != {'0': '2011', '1': '2012'}:
            errors.append('Codage annuel divergent')
        if int(hourly.weathersit.eq(4).sum()) != 3:
            errors.append('Support de weathersit=4 divergent')
        if dictionary['season_investigation']['readme_mapping'] == dictionary['season_investigation']['uci_mapping']:
            errors.append('Contradiction saisonnière effacée')
        if recomputed:
            for variable in dictionary['variables']:
                domain = recomputed['files']['hour.csv']['domains'][variable['name']]
                if (variable['distinct_count'] != domain['distinct_count']
                        or variable['observed_domain']['minimum'] != domain['minimum']
                        or variable['observed_domain']['maximum'] != domain['maximum']):
                    errors.append(f'Dictionnaire et qualité divergents : {variable["name"]}')
        return errors

    check('conventions_et_qualite_dictionnaire', conventions)

    def permanent_architecture():
        errors = []
        if {p.name for p in (root / 'data/raw').iterdir()} != {*EXPECTED_SHA256, '.gitkeep'}:
            errors.append('Fichier brut supplémentaire ou manquant')
        for directory in EMPTY_DIRECTORIES:
            path = root / directory
            if not (path / '.gitkeep').is_file():
                errors.append(f'.gitkeep absent : {directory}')
        if not (root / 'src/__init__.py').is_file():
            errors.append('Initialisation du paquet src absente')
        attributes = (root / '.gitattributes').read_text(encoding='utf-8')
        for filename in ['hour.csv', 'day.csv', 'Readme.txt', 'bike-sharing-dataset.zip']:
            if f'/data/raw/{filename} -text' not in attributes.splitlines():
                errors.append(f'Protection -text absente : {filename}')
        return errors

    def historical_architecture():
        errors = []
        for directory in EMPTY_DIRECTORIES:
            path = root / directory
            if path.exists() and any(p.name != '.gitkeep' for p in path.rglob('*')):
                errors.append(f'Développement prématuré : {directory}')
        application = root / 'application'
        allowed = {'assets', 'components', 'pages'}
        if any(p.name not in allowed for p in application.iterdir()):
            errors.append('Fichier applicatif prématuré')
        if (root / 'src/__init__.py').read_bytes() or sorted(
                p.name for p in (root / 'src').glob('*.py')) != ['__init__.py', 'data_inspection.py']:
            errors.append('Code source hors périmètre')
        if sorted(p.name for p in (root / 'manim/smoke_tests').glob('*.py')) != [
                'geometry_test.py', 'math_test.py', 'plot_test.py']:
            errors.append('Animation hors périmètre')
        return errors

    check('architecture_permanente', permanent_architecture)
    if historical_scope:
        check('perimetre_historique_1_5', historical_architecture)
    check('preservation_des_entrees', lambda: [] if before == file_snapshot(root)
          else ['Une entrée a changé pendant la validation'])
    report.update({
        'groups': {**{key: spec[key] for key in GROUPS}, 'target': spec['target']},
        'experimental_protocol': spec['split_policy'],
        'methodological_schedule': {
            'phase_2': 'Fixer les frontières sans cnt avant EDA guidant le modèle ; configuration reproductible.',
            'target_eda': 'train_only', 'physical_split_and_preprocessing': 'phase_3',
            'boundaries_computed_here': False,
        },
        'limitations': spec['limitations'],
        'remaining_decisions': ['Encodages et références', 'Standardisation train uniquement',
            'Ajout des candidates', 'Horizon et provenance météo', 'Support des catégories',
            'Post-traitement et affichage'],
        'input_sha256': before,
    })
    report['technical_status'] = 'PASS' if all(
        item['status'] == 'PASS' for item in report['checks']) else 'BLOCKED'
    return report


def write_json_report(report: dict, destination: Path) -> None:
    """Écrire un nouveau rapport strict ; refuser l'écrasement d'un fichier existant."""
    serialized = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)
    with Path(destination).open('x', encoding='utf-8') as target:
        target.write(serialized + '\n')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, help='Nouveau fichier JSON facultatif ; aucun écrasement')
    parser.add_argument('--historical-scope', action='store_true',
                        help='Vérifier aussi les restrictions de périmètre historiques de 1.5')
    options = parser.parse_args()
    try:
        report = validate_phase(PROJECT_ROOT, historical_scope=options.historical_scope)
        for item in report['checks']:
            print(f'{item["status"]} : {item["name"]}')
            for error in item['errors']:
                print(f'  {error}')
        print(f'Audit : {report["technical_status"]} ; {len(report["warnings"])} WARNING documentés.')
        print('Pytest, pip check et audit Git : commandes séparées, non exécutées par ce script.')
        if options.report:
            write_json_report(report, options.report)
        return 0 if report['technical_status'] == 'PASS' else 1
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print(f'Validation impossible : {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
