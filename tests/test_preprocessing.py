"""Tests fictifs de préparation, d'inférence et d'évolution de l'audit historique."""
import copy
import json
import warnings

import numpy as np
import pandas as pd
import pytest

from src.preprocessing import (BikeSharePreprocessor, PreprocessingWarning, SOURCE_FEATURES,
                               FORBIDDEN_FEATURES, partition_source)
from src.data_inspection import HOUR_COLUMNS
from scripts import validate_dataset_phase as audit
from test_dataset_phase_validation import project_copy


@pytest.fixture
def inputs():
    return pd.DataFrame({'season': [1, 1, 2, 2]*2, 'hr': [0, 1, 2, 3]*2,
        'workingday': [0]*4 + [1]*4, 'weathersit': [1, 2, 3, 4]*2,
        'temp': np.linspace(.1, .8, 8), 'hum': np.linspace(.2, .9, 8),
        'windspeed': np.linspace(.05, .4, 8)})


def fitted(variant, inputs):
    with pytest.warns(PreprocessingWarning, match='Catégories rares'):
        return BikeSharePreprocessor(variant).fit(inputs)


def transformed(processor, inputs):
    with pytest.warns(PreprocessingWarning, match='support rare'):
        return processor.transform(inputs)


@pytest.fixture
def fictive_source(inputs):
    future = inputs.iloc[:4].copy()
    features = pd.concat([inputs, future], ignore_index=True)
    frame = pd.DataFrame(index=range(12), columns=HOUR_COLUMNS)
    frame[SOURCE_FEATURES] = features
    frame['instant'] = np.arange(1, 13)
    frame['dteday'] = ['2011-01-01']*4 + ['2011-01-02']*4 + ['2011-01-03']*2 + ['2011-01-04']*2
    frame.loc[8:, 'hr'] = [0, 1, 0, 1]
    for name in ['yr', 'holiday', 'weekday']:
        frame[name] = 0
    frame['mnth'] = 1
    frame['atemp'] = .4
    frame['casual'] = 1
    frame['registered'] = np.arange(12)
    frame['cnt'] = frame.casual + frame.registered
    split = {'total_observations': 12, 'partitions': {
        'train': {'start_date': '2011-01-01', 'end_date': '2011-01-02', 'observations': 8},
        'validation': {'start_date': '2011-01-03', 'end_date': '2011-01-03', 'observations': 2},
        'test': {'start_date': '2011-01-04', 'end_date': '2011-01-04', 'observations': 2}}}
    return frame, split


def test_encoding_stable_order_and_forbidden_columns(inputs):
    processor = fitted('V1', inputs)
    matrix = transformed(processor, inputs)
    names = processor.get_feature_names()
    assert names == ['season_2', 'hr', 'workingday', 'weathersit_2', 'weathersit_3', 'weathersit_4', 'temp', 'hum', 'windspeed']
    np.testing.assert_array_equal(matrix[:, 0], inputs.season.eq(2))
    np.testing.assert_array_equal(matrix[:, 3], inputs.weathersit.eq(2))
    assert not FORBIDDEN_FEATURES.intersection(names)
    np.testing.assert_array_equal(matrix, transformed(processor, inputs.loc[:, list(reversed(SOURCE_FEATURES))]))


def test_train_standardization_and_binary_indicators(inputs):
    processor = fitted('V1', inputs)
    matrix = transformed(processor, inputs)
    for name in processor.numeric_columns:
        column = matrix[:, processor.get_feature_names().index(name)]
        assert column.mean() == pytest.approx(0, abs=1e-14)
        assert column.std(ddof=0) == pytest.approx(1)
        parameters = processor.to_dict()['numeric'][name]
        assert parameters['mean'] == pytest.approx(inputs[name].mean())
    for name in ['season_2', 'workingday', 'weathersit_4']:
        assert set(matrix[:, processor.get_feature_names().index(name)]) <= {0, 1}


def test_constant_numerical_feature_and_future_warning(inputs):
    inputs['temp'] = .1  # Constante non exactement représentable en binaire.
    processor = fitted('V2', inputs)
    parameters = processor.to_dict()['numeric']['temp']
    assert parameters['constant'] and parameters['scale'] == 1 and parameters['std_ddof_0'] == 0
    assert np.all(transformed(processor, inputs)[:, processor.get_feature_names().index('temp')] == 0)
    future = inputs.iloc[[0]].copy()
    future['temp'] = .2
    with pytest.warns(PreprocessingWarning, match='hors intervalle train'):
        matrix = processor.transform(future)
    assert matrix[0, processor.get_feature_names().index('temp')] == pytest.approx(.1)


def test_transform_requires_fit(inputs):
    with pytest.raises(ValueError, match='fit'):
        BikeSharePreprocessor().transform(inputs)


def test_invalid_inputs_and_no_implicit_coercion(inputs):
    processor = fitted('V1', inputs)
    invalid = [inputs.drop(columns='temp'), inputs.assign(cnt=1), inputs.assign(dteday='2011-01-01'),
        inputs.assign(hr=inputs.hr.astype(float)), inputs.assign(workingday=True),
        inputs.assign(temp='0.3'), inputs.assign(temp=np.nan), inputs.assign(temp=np.inf),
        inputs.assign(temp=1.01), inputs.assign(hr=24), inputs.assign(weathersit=5),
        inputs.loc[:, [*SOURCE_FEATURES, 'hr']], inputs.iloc[:0]]
    for bad in invalid:
        with pytest.raises(ValueError):
            processor.transform(bad)
    for name in FORBIDDEN_FEATURES:
        with pytest.raises(ValueError):
            processor.transform(inputs.assign(**{name: 1}))


def test_valid_but_unseen_category_rejected(inputs):
    processor = fitted('V2', inputs)
    future = inputs.iloc[[0]].copy()
    future['season'] = 4
    with pytest.warns(PreprocessingWarning, match='absentes de train'):
        with pytest.raises(ValueError, match='absentes de train'):
            processor.transform(future)


def test_single_observation_rare_and_observed_range_warning(inputs):
    processor = fitted('V2', inputs)
    before = processor.to_dict()
    future = inputs.iloc[[-1]].copy()
    future['temp'] = .95
    with pytest.warns(PreprocessingWarning) as caught:
        matrix = processor.transform(future)
    messages = ' '.join(str(item.message) for item in caught)
    assert 'support rare' in messages and 'hors intervalle train' in messages
    assert matrix.shape == (1, len(processor.get_feature_names())) and np.isfinite(matrix).all()
    assert processor.to_dict() == before


def test_hour_workingday_interactions_and_reference(inputs):
    processor = fitted('V2', inputs)
    matrix = transformed(processor, inputs)
    names = processor.get_feature_names()
    assert 'hr_0' not in names and 'hr_0_x_workingday' not in names
    assert len(names) == 14
    for hour in [1, 2, 3]:
        np.testing.assert_array_equal(matrix[:, names.index(f'hr_{hour}_x_workingday')],
                                     inputs.hr.eq(hour).astype(int) * inputs.workingday)
    assert not any(np.all(matrix[:, i] == 1) for i in range(matrix.shape[1]))


def test_partitions_preserve_alignment_and_reject_overlap(fictive_source):
    frame, split = fictive_source
    parts = partition_source(frame, split)
    assert [list(part.index) for part in parts.values()] == [list(range(8)), [8, 9], [10, 11]]
    assert pd.concat(parts.values()).equals(frame)
    bad = copy.deepcopy(split)
    bad['partitions']['validation']['start_date'] = '2011-01-02'
    with pytest.raises(ValueError, match='chevauchantes'):
        partition_source(frame, bad)
    bad = copy.deepcopy(split)
    bad['partitions']['train']['observations'] = 7
    with pytest.raises(ValueError, match='Effectif'):
        partition_source(frame, bad)


def test_future_changes_do_not_influence_train_parameters(fictive_source):
    frame, split = fictive_source
    original = partition_source(frame, split)
    altered = frame.copy()
    altered.loc[8:, ['temp', 'hum', 'windspeed']] = .99
    altered.loc[8:, 'cnt'] = 999999
    modified = partition_source(altered, split)
    for variant in ['V1', 'V2']:
        first = fitted(variant, original['train'].loc[:, SOURCE_FEATURES])
        second = fitted(variant, modified['train'].loc[:, SOURCE_FEATURES])
        assert first.to_dict() == second.to_dict()
        np.testing.assert_array_equal(transformed(first, original['train'].loc[:, SOURCE_FEATURES]),
                                      transformed(second, modified['train'].loc[:, SOURCE_FEATURES]))


def test_serialization_reload_determinism_and_copy_isolation(inputs, tmp_path):
    for variant in ['V1', 'V2']:
        first, second = fitted(variant, inputs), fitted(variant, inputs)
        path = tmp_path / f'{variant}.json'
        first.save(path)
        before = path.read_bytes()
        second.save(path)
        assert path.read_bytes() == before
        reloaded = BikeSharePreprocessor.load(path)
        np.testing.assert_array_equal(transformed(first, inputs), transformed(reloaded, inputs))
        changed = first.to_dict()
        changed['numeric']['temp']['mean'] = 123
        assert first.to_dict() == second.to_dict()
        broken = json.loads(before)
        broken['feature_names'].reverse()
        path.write_text(json.dumps(broken), encoding='utf-8')
        with pytest.raises(ValueError, match='Ordre'):
            BikeSharePreprocessor.load(path)


def test_permanent_audit_and_explicit_historical_scope(project_copy):
    # Les livrables futurs sont fictifs et restent dans la copie temporaire.
    (project_copy / 'notebooks/later.ipynb').write_text('{}', encoding='utf-8')
    (project_copy / 'src/later.py').write_text('# Fixture de périmètre', encoding='utf-8')
    assert audit.validate_phase(project_copy)['technical_status'] == 'PASS'
    historical = audit.validate_phase(project_copy, historical_scope=True)
    assert historical['technical_status'] == 'BLOCKED'
    assert any(c['name'] == 'perimetre_historique_1_5' and c['status'] == 'FAIL' for c in historical['checks'])
    # L'intégrité permanente reste bloquante, indépendamment du mode de périmètre.
    with (project_copy / 'data/raw/hour.csv').open('ab') as target:
        target.write(b'\n')
    assert audit.validate_phase(project_copy)['technical_status'] == 'BLOCKED'
