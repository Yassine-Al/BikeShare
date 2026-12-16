"""Comparaisons et journée complète avec les vrais artefacts V2, sans entraînement."""
from io import BytesIO
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from application.services.advanced import (PRESETS, WEATHER_FIELDS, compare_scenarios, export_csv,
    forecast_day, hourly_observations, input_signature)
from application.services.inference import InputError, ModelService, ROOT
from src.preprocessing import SOURCE_FEATURES


@pytest.fixture(scope='module')
def service():
    return ModelService(ROOT)


def frame(name='Morning rush hour'):
    return pd.DataFrame([PRESETS[name]], columns=SOURCE_FEATURES)


def open_page(name):
    app = AppTest.from_file(str(ROOT/'application/app.py'), default_timeout=40).run()
    return app.switch_page('pages/'+name+'.py').run()


def test_comparison_real_predictions_and_identical_scenarios(service):
    first, second = frame(), frame('Evening rush hour')
    comparison = compare_scenarios(service, first, second)
    expected = service.predict(pd.concat([first, second], ignore_index=True)).prediction_nonnegative
    np.testing.assert_allclose(comparison.table.prediction_nonnegative, expected)
    assert comparison.difference == expected[1]-expected[0]
    assert comparison.absolute_difference == abs(expected[1]-expected[0])
    assert comparison.relative_percent == pytest.approx((expected[1]-expected[0])/expected[0]*100)
    same = compare_scenarios(service, first, first)
    assert same.difference == same.absolute_difference == same.relative_percent == 0


def test_negative_predictions_zero_reference_and_swap(service):
    day = hourly_observations(dict(season=1, hr=0, workingday=1, weathersit=4, temp=0., hum=1., windspeed=1.))
    negative = day.iloc[[int(np.argmin(service.predict(day).prediction_raw))]]
    result = compare_scenarios(service, negative, frame())
    assert result.table.prediction_raw.iloc[0] < 0
    assert result.table.prediction_nonnegative.iloc[0] == 0 and result.relative_percent is None
    assert any(alert['kind'] == 'clipping' for alert in result.prediction.warnings)
    swapped = compare_scenarios(service, frame(), negative)
    assert swapped.difference == -result.difference and swapped.relative_percent == -100


def test_ordered_hours_batch_individual_and_total(service):
    observations = hourly_observations(PRESETS['Morning rush hour'])
    assert list(observations.columns) == SOURCE_FEATURES and observations.hr.tolist() == list(range(24))
    assert all(observations[field].nunique() == 1 for field in SOURCE_FEATURES if field != 'hr')
    spy = Mock(wraps=service)
    forecast = forecast_day(spy, observations)
    spy.predict.assert_called_once()
    individual = np.array([service.predict(observations.iloc[[hour]]).prediction_raw[0] for hour in range(24)])
    np.testing.assert_allclose(forecast.prediction.prediction_raw, individual, atol=1e-12, rtol=1e-12)
    values = np.maximum(0, individual)
    assert forecast.total == pytest.approx(values.sum())
    assert forecast.mean == pytest.approx(forecast.total/24)
    assert forecast.peak_hour == int(np.argmax(values))
    assert forecast.peak == pytest.approx(max(values))
    assert forecast.minimum_hour == int(np.argmin(values))
    assert forecast.clipped_hours == int(np.count_nonzero(individual < 0))
    assert forecast.total != float(forecast.prediction.display_count.sum())


def test_advanced_weather_and_invalid_rows_atomic(service):
    initial = hourly_observations(PRESETS['Clear weather'])
    weather = initial[['hr']+WEATHER_FIELDS].copy()
    weather.loc[8, ['temp', 'hum', 'windspeed']] = [.8, .9, .1]
    weather.loc[9, 'weathersit'] = 4
    observations = hourly_observations(PRESETS['Clear weather'], weather)
    before = weather.copy(deep=True)
    forecast = forecast_day(service, observations)
    assert forecast.table.loc[8, 'hum'] == .9 and len(forecast.table) == 24
    assert any(9 in alert['rows'] for alert in forecast.prediction.warnings if alert['kind'] == 'rare_category')
    pd.testing.assert_frame_equal(weather, before)
    for field, value in [('hum', 1.1), ('temp', np.nan), ('windspeed', np.inf), ('weathersit', 5)]:
        invalid = weather.copy()
        invalid.loc[7, field] = value
        with pytest.raises(InputError, match='No daily total'):
            forecast_day(service, hourly_observations(PRESETS['Clear weather'], invalid))
    fractional = weather.copy()
    fractional['weathersit'] = 1.5
    with pytest.raises(InputError):
        forecast_day(service, hourly_observations(PRESETS['Clear weather'], fractional))


def test_invalid_shapes_and_changing_daily_categories(service):
    observations = hourly_observations(PRESETS['Morning rush hour'])
    for invalid in [observations.iloc[:23], observations.iloc[::-1], observations.assign(season=range(24))]:
        with pytest.raises(InputError):
            forecast_day(service, invalid)
    for weather in [observations[['hr']+WEATHER_FIELDS].iloc[:23], observations[['hr']+WEATHER_FIELDS].iloc[::-1],
                    observations[['hr']+WEATHER_FIELDS].assign(hr=1.)]:
        with pytest.raises(InputError):
            hourly_observations(PRESETS['Clear weather'], weather)
    with pytest.raises(InputError):
        compare_scenarios(service, observations, frame())
    with pytest.raises(InputError):
        compare_scenarios(service, frame().assign(casual=0), frame())
    with pytest.raises(InputError):
        hourly_observations({'season': 1})


def test_ties_select_earliest_hour(service):
    # Sorties synthétiques explicites pour isoler le réducteur, pas des résultats du modèle.
    observations = hourly_observations(PRESETS['Clear weather'])
    prediction = service.predict(observations)
    prediction.prediction_nonnegative = np.zeros(24)
    prediction.prediction_nonnegative[[8, 17]] = 10
    mocked = Mock()
    mocked.predict.return_value = prediction
    result = forecast_day(mocked, observations)
    assert result.peak_hour == 8 and result.minimum_hour == 0 and result.total == 20


def test_exports_preserve_conditions_and_continuous_outputs(service):
    comparison = compare_scenarios(service, frame(), frame('Evening rush hour'))
    forecast = forecast_day(service, hourly_observations(PRESETS['Clear weather']))
    for table in [comparison.table, forecast.table]:
        restored = pd.read_csv(BytesIO(export_csv(table)))
        assert list(restored.columns) == list(table.columns)
        assert len(restored) == len(table)
        np.testing.assert_allclose(restored.prediction_raw, table.prediction_raw, atol=1e-12)
        np.testing.assert_allclose(restored.prediction_nonnegative, table.prediction_nonnegative, atol=1e-12)
        assert set(SOURCE_FEATURES).issubset(restored.columns)


def test_signatures_include_inputs_order_and_artifacts():
    first = hourly_observations(PRESETS['Morning rush hour'])
    signature = input_signature(first, 'model-a')
    assert signature != input_signature(first.assign(hum=.9), 'model-a')
    assert signature != input_signature(first.iloc[::-1], 'model-a')
    assert signature != input_signature(first, 'model-b')


@pytest.mark.parametrize('page', ['scenario_comparison', 'forecast'])
def test_new_pages_navigation_and_real_prediction(page):
    app = open_page(page)
    assert not app.exception and not app.error
    key = 'sc_compare' if page == 'scenario_comparison' else 'fc_generate'
    app.button(key=key).click().run()
    assert not app.exception and not app.error
    assert app.metric and app.get('plotly_chart') and app.get('download_button')


def test_comparison_copy_swap_one_variable_presets_reset_and_stale_result():
    app = open_page('scenario_comparison')
    app.button(key='sc_compare').click().run()
    original = app.session_state['sc_result'][1]
    app.button(key='sc_swap').click().run()
    assert 'sc_result' not in app.session_state
    app.button(key='sc_compare').click().run()
    assert app.session_state['sc_result'][1].difference == pytest.approx(-original.difference)
    app.button(key='sc_copy').click().run()
    app.button(key='sc_compare').click().run()
    assert app.session_state['sc_result'][1].difference == 0
    app.radio(key='sc_mode').set_value('Change one variable').run()
    app.selectbox(key='sc_variable').set_value('hr').run()
    app.slider(key='sc_b_hr').set_value(17).run()
    app.button(key='sc_compare').click().run()
    table = app.session_state['sc_result'][1].table
    assert table.hr.tolist() == [8, 17]
    assert all(table[field].nunique() == 1 for field in SOURCE_FEATURES if field != 'hr')
    app.button(key='sc_swap').click().run()
    assert not app.exception
    app.button(key='sc_compare').click().run()
    assert app.session_state['sc_result'][1].table.hr.tolist() == [17, 8]
    app.selectbox(key='sc_a_preset').set_value('Adverse weather').run()
    assert app.selectbox(key='sc_a_weather').value == 4 and 'sc_result' not in app.session_state
    app.button(key='sc_reset').click().run()
    assert not app.exception and app.selectbox(key='sc_a_weather').value == 3


def test_forecast_modes_stale_results_and_reset():
    app = open_page('forecast')
    app.button(key='fc_generate').click().run()
    assert app.session_state['fc_result'][1].table.hr.tolist() == list(range(24))
    app.slider(key='fc_temp').set_value(.8).run()
    assert 'fc_result' not in app.session_state and not app.metric
    app.radio(key='fc_mode').set_value('Advanced').run()
    assert app.get('data_editor') or app.dataframe
    app.button(key='fc_generate').click().run()
    assert not app.exception and len(app.session_state['fc_result'][1].table) == 24
    app.button(key='fc_reset').click().run()
    assert not app.exception and not app.metric and app.radio(key='fc_mode').value == 'Simple'


def test_advanced_editor_invalid_input_does_not_leave_daily_total():
    app = open_page('forecast')
    app.radio(key='fc_mode').set_value('Advanced').run()
    app.button(key='fc_generate').click().run()
    editor_key = 'fc_weather_editor_'+str(app.session_state['fc_editor_version'])
    # AppTest n'a pas d'éditeur natif : injecter le protocole officiel de session.
    app.session_state[editor_key] = {'edited_rows': {7: {'hum': None}}, 'added_rows': [], 'deleted_rows': []}
    app.button(key='fc_generate').click().run()
    assert not app.exception
    assert any('No daily total' in error.value for error in app.error)
    assert 'fc_result' not in app.session_state and not app.metric


def test_no_training_called_by_advanced_pages(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError('Training is forbidden in the application')
    from src.linear_regression import LinearRegressionScratch
    from src.preprocessing import BikeSharePreprocessor
    monkeypatch.setattr(LinearRegressionScratch, 'fit', forbidden)
    monkeypatch.setattr(BikeSharePreprocessor, 'fit', forbidden)
    for page, key in [('scenario_comparison', 'sc_compare'), ('forecast', 'fc_generate')]:
        app = open_page(page)
        app.button(key=key).click().run()
        assert not app.exception and not app.error
