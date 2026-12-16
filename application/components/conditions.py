"""Contrôles partagés ; les suffixes historiques préservent les clés de la phase 8."""
import streamlit as st

from application.services.inference import observation_from_form
from application.components.layout import section

DEFAULT_CONDITIONS = {'season': 1, 'hr': 8, 'workingday': 1, 'weathersit': 1,
                      'temp': .5, 'hum': .6, 'windspeed': .15}
SUFFIXES = {'season': 'season', 'hr': 'hr', 'workingday': 'working',
            'weathersit': 'weather', 'temp': 'temp', 'hum': 'humidity', 'windspeed': 'wind'}
WEATHER = {1: '1 · Clear or partly cloudy', 2: '2 · Mist or cloud',
           3: '3 · Light rain / snow / storm', 4: '4 · Severe rain / snow / fog'}


def set_conditions(prefix, values):
    for field, value in values.items():
        st.session_state[prefix+'_'+SUFFIXES[field]] = value*100 if field == 'hum' else value


def current_conditions(prefix):
    return {field: st.session_state.get(prefix+'_'+suffix, DEFAULT_CONDITIONS[field]*100)/100 if field == 'hum'
            else st.session_state.get(prefix+'_'+suffix, DEFAULT_CONDITIONS[field]) for field, suffix in SUFFIXES.items()}


def _control(prefix, field):
    fields = {field}
    if 'season' in fields:
        st.selectbox('Season code', [1, 2, 3, 4], format_func=lambda value: f'Season {value}',
            key=prefix+'_season', help='Original codes 1–4. Source seasonal descriptions conflict.')
    if 'hr' in fields:
        st.slider('Hour', 0, 23, key=prefix+'_hr', format='%02d:00')
    if 'workingday' in fields:
        st.selectbox('Day type', [1, 0], format_func=lambda value: 'Working day' if value else 'Non-working day',
            key=prefix+'_working')
    if 'weathersit' in fields:
        st.selectbox('Weather category', list(WEATHER), format_func=lambda value: WEATHER[value], key=prefix+'_weather',
            help='Weather 4 has only three training observations.')
    if 'temp' in fields:
        st.slider('Temperature · normalized', 0., 1., step=.01, key=prefix+'_temp',
            help='Dataset scale [0,1]. Source normalization formulas conflict; no Celsius inverse is applied.')
    if 'hum' in fields:
        st.slider('Relative humidity (%)', 0., 100., step=1., key=prefix+'_humidity',
            help='Converted explicitly: hum = percentage / 100.')
    if 'windspeed' in fields:
        st.slider('Wind speed · normalized', 0., 1., step=.01, key=prefix+'_wind',
            help='Dataset scale [0,1]. Physical wind units are unconfirmed; no physical-unit conversion.')


def condition_controls(prefix, fields=None):
    """Contrôles natifs compacts et adaptatifs ; sept sources sans transformation nouvelle."""
    for field, value in DEFAULT_CONDITIONS.items():
        st.session_state.setdefault(prefix+'_'+SUFFIXES[field], value*100 if field == 'hum' else value)
    fields = set(SUFFIXES if fields is None else fields)
    groups = [
        ('01','Time and calendar','Original season code and historical day type.', ['season','hr','workingday']),
        ('02','Weather conditions','Manual assumptions, without live weather retrieval.', ['weathersit']),
        ('03','Environmental conditions','Dataset scales; humidity is entered as a percentage.', ['temp','hum','windspeed'])]
    for number, title, description, order in groups:
        visible = [field for field in order if field in fields]
        if not visible:
            continue
        section(number, title, description)
        # Les colonnes natives se replient sur petit écran, sans CSS interne.
        for column, field in zip(st.columns(len(visible), gap='small', wrap=True), visible):
            with column:
                _control(prefix, field)
    values = current_conditions(prefix)
    return observation_from_form(values['season'], values['hr'], values['workingday'], values['weathersit'],
                                 values['temp'], values['hum']*100, values['windspeed'])
