"""Service indépendant et flux Streamlit, avec les artefacts figés des phases 6/7."""
from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from application.services.inference import ModelService, ArtifactError, InputError, ROOT, bundle_fingerprint, observation_from_form
from application.services.data import read_reports, read_training_data, filter_training
from application.services.demo import gradient_demo
from scripts.validate_data_dictionary import strict_json_load
from src.linear_regression import LinearRegressionScratch
from src.preprocessing import BikeSharePreprocessor, SOURCE_FEATURES


@pytest.fixture(scope='module')
def service():
    return ModelService(ROOT)


@pytest.fixture(scope='module')
def train():
    return read_training_data(ROOT)


@pytest.fixture
def artifact_copy(tmp_path):
    registry = strict_json_load(ROOT/'models/trained/model_registry.json')
    selection = strict_json_load(ROOT/'models/trained/selection_manifest.json')
    names = set(selection['locked_files']) | {'models/trained/model_registry.json','models/trained/selection_manifest.json',
        'reports/evaluation_summary.json','reports/model_test_predictions.csv','models/trained/evaluation_receipt.json',
        'docs/data_dictionary.json'}
    for name in names:
        destination = tmp_path/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/name,destination)
    return tmp_path


def test_service_real_observation_batch_and_saved_model_equivalence(service,train):
    observations = train.loc[:3,SOURCE_FEATURES].copy()
    before = observations.copy(deep=True)
    result = service.predict(observations)
    processor = BikeSharePreprocessor.load(ROOT/'models/preprocessors/v2.json')
    model = LinearRegressionScratch.load(ROOT/'models/trained/v2.json')
    expected = model.predict(processor.transform(observations))
    np.testing.assert_array_equal(result.prediction_raw,expected)
    np.testing.assert_array_equal(result.prediction_nonnegative,np.maximum(0,expected))
    np.testing.assert_array_equal(result.display_count,np.floor(np.maximum(0,expected)+.5).astype(int))
    assert result.prediction_raw.shape == (4,)
    pd.testing.assert_frame_equal(observations,before)
    training = read_reports(ROOT)['training']
    one = pd.DataFrame([training['variants']['V2']['raw_train_observation']])
    assert service.predict(one).prediction_raw[0] == training['variants']['V2']['raw_train_observation_prediction']
    assert len(service.metadata['feature_names']) == 56 and service.metadata['model_name'] == 'V2'


def test_input_contract_humidity_and_invalid_values(service,train):
    first = train.loc[:0,SOURCE_FEATURES].copy()
    for field,value in [('season',5),('hr',24),('weathersit',0),('temp',np.nan),('hum',1.1),('windspeed',np.inf)]:
        invalid = first.copy()
        invalid[field] = value
        with pytest.raises(InputError):
            service.predict(invalid)
    with pytest.raises(InputError):
        service.predict(first.assign(casual=1))
    with pytest.raises(InputError):
        service.predict(first.assign(workingday=True))
    with pytest.raises(InputError):
        service.predict(first.iloc[:0])
    observation = observation_from_form(1,8,1,1,.5,75.,.15)
    assert list(observation.columns) == SOURCE_FEATURES and observation.hum.iloc[0] == .75
    for invalid in [-1,101,np.nan,True,'75']:
        with pytest.raises(InputError):
            observation_from_form(1,8,1,1,.5,invalid,.15)


def test_rare_category_ranges_and_real_negative_predictions(service,train):
    example = observation_from_form(1,2,1,4,0.,60.,1.)
    result = service.predict(example)
    assert any(w['kind'] == 'rare_category' and '3 training observations' in w['message'] for w in result.warnings)
    assert {w['feature'] for w in result.warnings if w['kind'] == 'outside_training_range'} == {'temp','windspeed'}
    batch = service.predict(train.loc[:,SOURCE_FEATURES])
    negative = batch.prediction_raw < 0
    assert negative.any()
    assert np.all(batch.prediction_nonnegative[negative] == 0)
    assert any(w['kind'] == 'clipping' for w in batch.warnings)


def test_missing_corrupt_artifacts_and_cache_invalidation(artifact_copy,monkeypatch):
    from application.services import cache
    monkeypatch.setattr(cache,'ROOT',artifact_copy)
    first_fingerprint = bundle_fingerprint(artifact_copy)
    first = cache.get_model()
    registry = artifact_copy/'models/trained/model_registry.json'
    registry.write_bytes(registry.read_bytes()+b' ')
    assert bundle_fingerprint(artifact_copy) != first_fingerprint
    assert cache.get_model() is not first
    model = artifact_copy/'models/trained/v2.json'
    model.write_bytes(model.read_bytes()+b'changed')
    with pytest.raises(ArtifactError):
        cache.get_model()
    model.unlink()
    with pytest.raises(ArtifactError):
        ModelService(artifact_copy)


def test_reports_and_training_only_filters(train):
    reports = read_reports(ROOT)
    assert reports['registry']['principal_model'] == 'V2'
    assert len(train) == 12163 and train.dteday.max() == pd.Timestamp('2012-05-26')
    filtered = filter_training(train,'2011-01-01','2011-01-01',[1],(8,9),[0],[1,2,3,4])
    assert len(filtered) and filtered.hr.between(8,9).all()
    assert 'casual' in filtered and 'registered' in filtered
    csv = filtered.to_csv(index=False,date_format='%Y-%m-%d')
    assert len(csv.splitlines()) == len(filtered)+1
    with pytest.raises(ValueError):
        filter_training(train,'2012-01-02','2011-01-01',[1],(0,23),[0,1],[1])


def test_report_corruption_is_not_silently_accepted(artifact_copy):
    path = artifact_copy/'reports/evaluation_summary.json'
    path.write_bytes(path.read_bytes()+b'changed')
    with pytest.raises(ArtifactError):
        read_reports(artifact_copy)


@pytest.mark.parametrize('page', ['overview','data_explorer','data_analytics','demand_prediction','model_performance','how_it_works'])
def test_six_pages_with_native_navigation(page):
    app = AppTest.from_file(str(ROOT/'application/app.py'),default_timeout=40).run()
    if page != 'overview':
        app.switch_page('pages/'+page+'.py').run()
    assert not app.exception
    assert not app.error
    assert app.get('plotly_chart') or page in ['data_explorer','demand_prediction']


def test_prediction_form_submit_rare_warning_and_reset():
    app = AppTest.from_file(str(ROOT/'application/app.py'),default_timeout=40).run()
    app.switch_page('pages/demand_prediction.py').run()
    app.selectbox(key='p_weather').set_value(4)
    app.slider(key='p_temp').set_value(0.)
    app.slider(key='p_humidity').set_value(75.)
    app.slider(key='p_wind').set_value(1.)
    next(button for button in app.button if button.label == 'Predict Demand').click().run()
    assert not app.exception and app.metric[0].value != '—'
    assert any('3 training observations' in message.value for message in app.warning)
    assert app.session_state['prediction_conditions']['hum'] == .75
    app.button(key='p_reset').click().run()
    assert app.metric[0].value == '—' and app.slider(key='p_humidity').value == 60.


def test_explorer_empty_filter_and_performance_partition():
    app = AppTest.from_file(str(ROOT/'application/app.py'),default_timeout=40).run()
    app.switch_page('pages/data_explorer.py').run()
    assert len(app.dataframe[0].value) == 25
    app.multiselect(key='e_seasons').set_value([]).run()
    assert any('No training observations' in message.value for message in app.info)
    app.switch_page('pages/model_performance.py').run()
    app.selectbox(key='perf_partition').set_value('validation').run()
    assert not app.exception
    assert any('Detailed prediction series' in message.value for message in app.info)
    expected = read_reports()['training']['comparisons']['V2']['validation']['raw']['mae']
    assert app.metric[0].value == f'{expected:.2f}'


def test_synthetic_demo_convergence_divergence_and_ui():
    stable = gradient_demo(.2,60)
    assert stable['costs'][-1] < stable['costs'][0] and stable['converged']
    unstable = gradient_demo(1.2,80)
    assert unstable['stopped_for_growth'] and not unstable['converged']
    app = AppTest.from_file(str(ROOT/'application/app.py'),default_timeout=40).run()
    app.switch_page('pages/how_it_works.py').run()
    app.slider(key='demo_alpha').set_value(1.2).run()
    assert not app.exception and any('diverges' in message.value for message in app.warning)
