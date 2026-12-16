"""Valider le contrat du dictionnaire avec des observations fictives hors ligne."""
import copy
import json

import pandas as pd
import pytest

from scripts import validate_data_dictionary as validator


@pytest.fixture
def example():
    """Deux lignes fictives, distinctes, sans recours aux données ou au réseau UCI."""
    frame=pd.DataFrame([[1,'2011-01-03',1,0,1,0,0,1,1,1,.5,.5,.4,.2,1,2,3],
                        [2,'2011-01-03',1,0,1,1,0,1,1,2,.6,.7,.5,.3,2,3,5]],columns=validator.NAMES)
    semantics={'instant':'identifier','dteday':'date','season':'nominal_category','yr':'binary_category',
        'mnth':'cyclic_category','hr':'cyclic_category','holiday':'binary_category','weekday':'cyclic_category',
        'workingday':'binary_category','weathersit':'ordinal_weather_category',
        **{n:'continuous_normalized' for n in ['temp','atemp','hum','windspeed']},
        **{n:'discrete_count' for n in ['casual','registered','cnt']}}
    code_domains={'season':range(1,5),'yr':range(2),'mnth':range(1,13),'hr':range(24),
        'holiday':range(2),'weekday':range(7),'workingday':range(2),'weathersit':range(1,5)}
    variables=[]
    for name in validator.NAMES:
        variables.append({'name':name,'label_fr':'Libellé fictif','label_en':'Fictive label',
            'description_fr':'Description de test','description_en':'Test description',
            'category':validator.EXPECTED_CATEGORIES[name],'storage_type':str(frame[name].dtype),
            'semantic_type':semantics[name],'documented_domain':'Domaine fictif documenté',
            'observed_domain':validator.observed_domain(frame[name],name),'distinct_count':int(frame[name].nunique()),
            'unit':{'original':None,'dataset':None},'encoding':{str(c):f'Code {c}' for c in code_domains[name]} if name in code_domains else None,
            'example':{'instant':1,'value':validator.plain(frame.iloc[0][name])},
            'availability_at_prediction':'Hypothèse explicite de test',
            'leakage_risk':{'level':'DIRECT_TARGET_COMPONENT' if name in ['casual','registered'] else 'TARGET' if name=='cnt' else 'LOW','reason':'Motif de test'},
            'related_variables':[],'future_processing_notes':'Aucun traitement exécuté',
            'interpretation_precautions':'Ne pas surinterpréter','documentation_status':'CONFIRMED',
            'sources':['fixture'],'evidence':[{'kind':'OBSERVED','text':'Exemple fictif de test'}],'is_target':name=='cnt'})
    return {'sources':{'fixture':{'path':'fixture.csv'}},'variables':variables},frame


def test_seventeen_unique_ordered_variables(example):
    dictionary,frame=example
    assert validator.validate_dictionary(dictionary,frame)==[]
    assert [v['name'] for v in dictionary['variables']]==validator.NAMES


def test_duplicate_names_detected(example):
    dictionary,frame=example;dictionary['variables'][1]['name']='instant'
    assert any('dupliqués' in e for e in validator.validate_dictionary(dictionary,frame))


def test_header_order_mismatch(example):
    dictionary,frame=example
    assert any('En-tête' in e for e in validator.validate_dictionary(dictionary,frame[list(reversed(frame.columns))]))


def test_missing_variable(example):
    dictionary,frame=example;dictionary['variables'].pop()
    assert any('17 variables' in e for e in validator.validate_dictionary(dictionary,frame))


def test_missing_required_field(example):
    dictionary,frame=example;del dictionary['variables'][0]['description_fr']
    assert any('champs absents' in e for e in validator.validate_dictionary(dictionary,frame))


@pytest.mark.parametrize('field,value,message',[
    ('semantic_type','inconnu','sémantique'),('semantic_type','continuous_normalized','sémantique'),
    ('category','unknown','catégorie'),('documentation_status','MAYBE','statut'),
    ('distinct_count',999,'cardinalité'),('storage_type','float64','stockage'),
    ('sources',['absent'],'source')])
def test_invalid_contract_fields(example,field,value,message):
    dictionary,frame=example;dictionary['variables'][0][field]=value
    assert any(message in e for e in validator.validate_dictionary(dictionary,frame))


def test_observed_domain_mismatch(example):
    dictionary,frame=example;dictionary['variables'][0]['observed_domain']['maximum']=999
    assert any('domaine observé' in e for e in validator.validate_dictionary(dictionary,frame))


def test_categorical_codes_incomplete(example):
    dictionary,frame=example;dictionary['variables'][2]['encoding'].pop('4')
    assert any('domaine des codes' in e for e in validator.validate_dictionary(dictionary,frame))


def test_nonexistent_example(example):
    dictionary,frame=example;dictionary['variables'][0]['example']['value']=999
    assert any('exemple invalide' in e for e in validator.validate_dictionary(dictionary,frame))


def test_example_must_match_its_record(example):
    dictionary,frame=example;dictionary['variables'][10]['example']['value']=.6
    assert any('exemple invalide' in e for e in validator.validate_dictionary(dictionary,frame))


def test_target_identification(example):
    dictionary,frame=example;dictionary['variables'][-1]['is_target']=False
    assert any('cible' in e for e in validator.validate_dictionary(dictionary,frame))


@pytest.mark.parametrize('name',['casual','registered'])
def test_direct_leakage_components(example,name):
    dictionary,frame=example
    next(v for v in dictionary['variables'] if v['name']==name)['leakage_risk']['level']='LOW'
    assert any('fuite incorrect' in e for e in validator.validate_dictionary(dictionary,frame))


def test_valid_strict_json(tmp_path,example):
    dictionary,_=example;path=tmp_path/'dictionary.json'
    path.write_text(json.dumps(dictionary,allow_nan=False),encoding='utf-8')
    assert validator.strict_json_load(path)==dictionary


@pytest.mark.parametrize('constant',['NaN','Infinity','-Infinity'])
def test_nonstandard_json_rejected(tmp_path,constant):
    path=tmp_path/'invalid.json';path.write_text('{"value":'+constant+'}',encoding='utf-8')
    with pytest.raises(ValueError,match='Constante JSON'):
        validator.strict_json_load(path)


def test_duplicate_json_keys_rejected(tmp_path):
    path=tmp_path/'duplicate.json';path.write_text('{"x":1,"x":2}',encoding='utf-8')
    with pytest.raises(ValueError,match='dupliquée'):
        validator.strict_json_load(path)


@pytest.mark.parametrize('path',[r'C:\private\source.csv','/home/member/source.csv',r'\\server\share\source.csv'])
def test_absolute_paths_rejected(example,path):
    dictionary,frame=example;dictionary['sources']['fixture']['path']=path
    assert any('Chemin absolu' in e for e in validator.validate_dictionary(dictionary,frame))


def test_unknown_information_can_remain_null(example):
    dictionary,frame=example;wind=dictionary['variables'][13]
    wind['documentation_status']='UNRESOLVED';wind['unit']['original']=None
    assert validator.validate_dictionary(dictionary,frame)==[]


@pytest.mark.parametrize('name',['season','temp','atemp'])
def test_documented_ambiguities_are_accepted(example,name):
    dictionary,frame=example;item=next(v for v in dictionary['variables'] if v['name']==name)
    item['documentation_status']='UNRESOLVED'
    item['interpretation_precautions']='Conserver le code ou la valeur normalisée sans inventer une interprétation.'
    assert validator.validate_dictionary(dictionary,frame)==[]


def test_unresolved_without_precaution_rejected(example):
    dictionary,frame=example;dictionary['variables'][10].update(documentation_status='UNRESOLVED',interpretation_precautions='')
    assert any('ambiguïté sans précaution' in e for e in validator.validate_dictionary(dictionary,frame))


def test_validation_preserves_inputs(example):
    dictionary,frame=example;before=copy.deepcopy(dictionary);original=frame.copy(deep=True)
    validator.validate_dictionary(dictionary,frame)
    assert dictionary==before
    pd.testing.assert_frame_equal(frame,original)


def test_cli_returns_nonzero_on_invalid_dictionary(tmp_path,example,monkeypatch,capsys):
    dictionary,frame=example;dictionary['variables'].pop()
    (tmp_path/'docs').mkdir();(tmp_path/'data/raw').mkdir(parents=True)
    (tmp_path/'docs/data_dictionary.json').write_text(json.dumps(dictionary),encoding='utf-8')
    frame.to_csv(tmp_path/'data/raw/hour.csv',index=False)
    monkeypatch.setattr(validator,'PROJECT_ROOT',tmp_path)
    assert validator.main()==1
    assert '17 variables' in capsys.readouterr().err
