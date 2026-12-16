"""Parcours de la refonte ; vrais artefacts sauvegardés, sans entraînement."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def open_page(page):
    app = AppTest.from_file(str(ROOT/'application/app.py'), default_timeout=40).run()
    app.switch_page('pages/'+page+'.py').run()
    assert not app.exception and not app.error
    return app


@pytest.mark.parametrize('section,count', [
    ('Demand patterns', 2), ('Time analysis', 2),
    ('Weather analysis', 2), ('Feature relationships', 3)])
def test_only_active_analytics_section_is_rendered(section, count):
    app = open_page('data_analytics')
    app.radio(key='a_section').set_value(section).run()
    assert not app.exception and not app.error
    assert len(app.get('plotly_chart')) == count
    app.multiselect(key='a_seasons').set_value([]).run()
    assert not app.get('plotly_chart')
    assert any('No training observations' in message.value for message in app.info)


def test_explorer_reset_search_and_page_after_filter_change():
    app = open_page('data_explorer')
    app.number_input(key='e_page').set_value(3).run()
    app.slider(key='e_hours').set_value((8,9)).run()
    assert app.number_input(key='e_page').value == 1
    assert app.dataframe[0].value.hr.between(8,9).all()
    app.text_input(key='e_dictionary_search').set_value('humidity').run()
    assert 'hum' in app.dataframe[-1].value.Variable.tolist()
    app.multiselect(key='e_seasons').set_value([]).run()
    app.button(key='e_reset').click().run()
    assert not app.exception and not app.error
    assert app.multiselect(key='e_seasons').value == [1,2,3,4]
    assert app.slider(key='e_hours').value == (0,23)
    assert len(app.dataframe[0].value) == 25
    assert app.text_input(key='e_dictionary_search').value == ''
    assert app.get('download_button')


def test_prediction_preset_exact_result_stale_clear_and_reset(monkeypatch):
    from src.linear_regression import LinearRegressionScratch
    from src.preprocessing import BikeSharePreprocessor

    def forbidden(*args, **kwargs):
        raise AssertionError('Aucun entraînement autorisé dans le parcours UI')

    monkeypatch.setattr(LinearRegressionScratch, 'fit', forbidden)
    monkeypatch.setattr(BikeSharePreprocessor, 'fit', forbidden)
    app = open_page('demand_prediction')
    app.selectbox(key='p_preset').set_value('Rainy working-day morning').run()
    app.button(key='p_predict').click().run()
    result = app.session_state['prediction_result']
    assert result.prediction_raw[0] == pytest.approx(383.0844085754328, abs=1e-12)
    assert app.session_state['prediction_conditions']['hum'] == .8
    app.slider(key='p_hr').set_value(9).run()
    assert 'prediction_result' not in app.session_state
    assert 'prediction_conditions' not in app.session_state
    assert app.metric[0].value == '—'
    app.button(key='p_predict').click().run()
    assert 'prediction_result' in app.session_state
    app.button(key='p_reset').click().run()
    assert app.selectbox(key='p_preset').value == 'Custom conditions'
    assert app.metric[0].value == '—'
    assert not app.exception and not app.error


def test_pipeline_steps_and_all_four_original_videos():
    app = open_page('how_it_works')
    for step in ['Dataset','Preprocessing','Linear regression','Gradient descent','Prediction']:
        app.radio(key='learn_step').set_value(step).run()
        assert not app.exception and not app.error
    for label in app.selectbox(key='learn_video').options:
        app.selectbox(key='learn_video').select(label).run()
        assert not app.exception and not app.error
        assert len(app.get('video')) == 1
        video = app.get('video')[0].proto
        assert not video.autoplay and not video.loop


def test_forecast_summary_retains_full_inputs_and_unrounded_csv():
    app = open_page('forecast')
    app.button(key='fc_generate').click().run()
    forecast = app.session_state['fc_result'][1]
    assert len(app.dataframe[0].value.columns) == 4
    assert set(['season','temp','hum','windspeed']).issubset(app.dataframe[-1].value.columns)
    assert forecast.total == pytest.approx(forecast.table.prediction_nonnegative.sum(), abs=1e-12)
    assert app.get('download_button')
    assert not app.exception and not app.error
