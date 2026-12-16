"""Contrats fictifs hors ligne : aucun apprentissage ou accès aux lignes UCI."""
import copy
import json
from pathlib import Path

import pytest

from scripts import validate_feature_spec as validator


@pytest.fixture
def configuration():
    """Réutiliser le schéma du projet avec des métadonnées explicitement fictives."""
    template=Path(__file__).resolve().parents[1]/'config/feature_spec.json'
    spec=json.loads(template.read_text(encoding='utf-8'))
    dictionary={'variables':[]}
    spec['dataset']['observations']=2
    for name in validator.NAMES:
        source={field:copy.deepcopy(spec['feature_definitions'][name][field])
                for field in ['storage_type','semantic_type','documentation_status']}
        source.update(name=name,documented_domain='Domaine fictif de test',
            unit={'original':None,'dataset':'unité fictive'},
            observed_domain={'minimum':0,'maximum':1,'values':None},distinct_count=2)
        domain=spec['feature_definitions'][name]['allowed_domain']
        if domain['kind']=='integer_category':
            source['encoding']={str(code):f'Code fictif {code}' for code in domain['values']}
            observed=domain['values'][:2]
            source['observed_domain']={'minimum':observed[0],'maximum':observed[-1],'values':observed}
        else: source['encoding']=None
        if name=='dteday': source['observed_domain']={'minimum':'2011-01-01','maximum':'2011-01-02','values':None}
        for field in ['storage_type','semantic_type','documented_domain','observed_domain','unit','documentation_status']:
            spec['feature_definitions'][name][field]=copy.deepcopy(source[field])
        dictionary['variables'].append(source)
        for contract_field in spec['input_contract']['fields']:
            if contract_field['name']==name:
                for field in ['semantic_type','observed_domain','unit','documentation_status']:
                    contract_field[field]=copy.deepcopy(source[field])
    return spec,dictionary,list(validator.NAMES)


def errors(configuration):
    return validator.validate_feature_spec(*configuration)


def test_conforming_configuration(configuration):
    assert errors(configuration)==[]


def test_missing_required_field(configuration):
    del configuration[0]['input_contract']
    assert any('obligatoires' in e for e in errors(configuration))


def test_missing_required_variable(configuration):
    configuration[0]['baseline_features'].remove('temp')
    assert any('17 colonnes' in e for e in errors(configuration))


def test_unknown_feature(configuration):
    configuration[0]['candidate_features'].append('unknown_feature')
    assert any('inconnue' in e for e in errors(configuration))


def test_duplicate_feature(configuration):
    configuration[0]['baseline_features'].append('hr')
    assert any('dupliquée' in e for e in errors(configuration))


def test_overlap_between_groups(configuration):
    configuration[0]['candidate_features'].append('season')
    assert any('Recouvrement' in e for e in errors(configuration))


def test_wrong_target(configuration):
    configuration[0]['target']='registered'
    assert any('cible unique' in e for e in errors(configuration))


def test_target_used_as_feature(configuration):
    configuration[0]['baseline_features'].append('cnt')
    assert any('Cible interdite' in e for e in errors(configuration))


@pytest.mark.parametrize('name',['casual','registered','instant','yr','dteday'])
def test_forbidden_numeric_inputs(configuration,name):
    configuration[0]['baseline_features'].append(name)
    assert any(f'{name}: entrée numérique interdite' in e for e in errors(configuration))


def test_allowed_domain_incompatible(configuration):
    configuration[0]['feature_definitions']['temp']['allowed_domain']['maximum']=100
    assert any('domaine autorisé' in e for e in errors(configuration))


def test_observed_domain_incompatible(configuration):
    configuration[0]['feature_definitions']['hum']['observed_domain']['maximum']=999
    assert any('observed_domain' in e for e in errors(configuration))


def test_storage_type_incompatible(configuration):
    configuration[0]['feature_definitions']['hr']['storage_type']='float64'
    assert any('storage_type' in e for e in errors(configuration))


def test_incomplete_input_contract(configuration):
    configuration[0]['input_contract']['fields'].pop()
    assert any('entrée incomplet' in e for e in errors(configuration))


def test_feature_order_inconsistent(configuration):
    configuration[0]['input_contract']['source_order'].reverse()
    assert any('Ordre des entrées' in e for e in errors(configuration))


def test_contract_observed_domain_incompatible(configuration):
    configuration[0]['input_contract']['fields'][0]['observed_domain']['minimum']=999
    assert any('contrat entrée incompatible' in e for e in errors(configuration))


@pytest.mark.parametrize('field,value',[
    ('method','random'),('shuffle',True),('group_by',None),('split_performed',True),
    ('test_role','feature_selection'),('target_eda_scope','full_dataset'),('fix_before_target_eda',False)])
def test_invalid_temporal_policy(configuration,field,value):
    configuration[0]['split_policy'][field]=value
    assert any('Politique temporelle' in e for e in errors(configuration))


def test_invalid_split_fractions(configuration):
    configuration[0]['split_policy']['approximate_fractions']={'train':.8,'validation':.1,'test':.1}
    assert any('Proportions' in e for e in errors(configuration))


@pytest.mark.parametrize('path',[r'C:\member\data.csv','/home/member/data.csv',r'\\server\share\data.csv'])
def test_nonportable_path(configuration,path):
    configuration[0]['dataset']['primary_path']=path
    assert any('Chemin absolu' in e for e in errors(configuration))


@pytest.mark.parametrize('key',['mean_','scaler_mean','fitted_categories','preprocessing_parameters','coefficients'])
def test_premature_parameters_rejected(configuration,key):
    configuration[0]['baseline_strategy']['extra']={key:[.1,.2]}
    assert any('prématuré' in e for e in errors(configuration))


def test_target_components_leakage_rule(configuration):
    configuration[0]['leakage_rules']['forbidden_target_components']=['casual']
    assert any('anti-fuite' in e for e in errors(configuration))


def test_preprocessing_must_fit_train_only(configuration):
    configuration[0]['leakage_rules']['fit_learnable_transformations_on']='full_dataset'
    assert any('anti-fuite' in e for e in errors(configuration))


def test_unseen_category_not_claimed_learned(configuration):
    configuration[0]['input_contract']['known_but_unseen_in_training']='accept_silently'
    assert any('Politiques entrée' in e for e in errors(configuration))


def test_date_context_separate(configuration):
    configuration[0]['input_contract']['context_columns_separate_from_numeric_input']=[]
    assert any('Date brute' in e for e in errors(configuration))


def test_raw_and_processed_outputs_distinguished(configuration):
    configuration[0]['output_contract']['distinguish_raw_and_postprocessed_metrics']=False
    assert any('métriques non conformes' in e for e in errors(configuration))


def test_no_uncomputed_uncertainty_promised(configuration):
    configuration[0]['output_contract']['fields']['probability']={'type':'number'}
    assert any('promesses non prévues' in e for e in errors(configuration))


def test_both_models_linear_in_coefficients(configuration):
    configuration[0]['optimized_strategy']['linear_in_coefficients']=False
    assert any('algorithme' in e for e in errors(configuration))


def test_v1_weather_codes_categorical(configuration):
    configuration[0]['baseline_strategy']['planned_encoding']['weathersit']='numeric_identity'
    assert any('Représentations V1' in e for e in errors(configuration))


def test_unknown_unit_may_remain_null(configuration):
    assert configuration[0]['unresolved_conventions']['wind_unit'] is None
    assert errors(configuration)==[]


def test_real_csv_header_mismatch(configuration):
    configuration[2].reverse()
    assert any('En-tête' in e for e in errors(configuration))


def test_valid_strict_json(tmp_path,configuration):
    path=tmp_path/'fictive.json'
    path.write_text(json.dumps(configuration[0],allow_nan=False),encoding='utf-8')
    assert validator.strict_json_load(path)==configuration[0]


def test_validation_preserves_configuration(configuration):
    before=copy.deepcopy(configuration)
    assert errors(configuration)==[]
    assert configuration==before


def test_cli_failure_returns_nonzero(tmp_path,configuration,monkeypatch,capsys):
    spec,dictionary,header=configuration;spec['target']='wrong'
    for directory in ['config','docs','data/raw']:(tmp_path/directory).mkdir(parents=True,exist_ok=True)
    (tmp_path/'config/feature_spec.json').write_text(json.dumps(spec),encoding='utf-8')
    (tmp_path/'docs/data_dictionary.json').write_text(json.dumps(dictionary),encoding='utf-8')
    (tmp_path/'data/raw/hour.csv').write_text(','.join(header)+'\n',encoding='utf-8')
    monkeypatch.setattr(validator,'PROJECT_ROOT',tmp_path)
    assert validator.main()==1
    assert 'cible unique' in capsys.readouterr().err
