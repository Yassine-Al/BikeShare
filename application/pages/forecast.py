"""Estimation conditionnelle complète de 24 heures, avec un seul appel batch."""
import plotly.express as px
import streamlit as st

from application.components.charts import chart
from application.components.conditions import DEFAULT_CONDITIONS, condition_controls, set_conditions
from application.components.layout import guarded_page, metric_row, page_header, section, stat_cards
from application.services.advanced import WEATHER_FIELDS, export_csv, forecast_day, hourly_observations, input_signature
from application.services.cache import get_model


def reset():
    set_conditions('fc', DEFAULT_CONDITIONS)
    st.session_state['fc_mode'] = 'Simple'
    st.session_state['fc_editor_version'] = st.session_state.get('fc_editor_version', 0)+1
    st.session_state.pop('fc_result', None)


def replace_weather():
    st.session_state['fc_editor_version'] = st.session_state.get('fc_editor_version', 0)+1
    st.session_state.pop('fc_result', None)


@guarded_page
def render():
    model = get_model()
    page_header('EXPLORE / 24H FORECAST', 'A day, hour by hour.',
        'A conditional estimate under your assumptions, not a guaranteed operational forecast. No live weather is retrieved.')
    st.session_state.setdefault('fc_editor_version', 0)
    controls, description = st.columns([1.15, 1], gap='large')
    with controls.container(border=True):
        st.radio('Forecast mode', ['Simple', 'Advanced'], key='fc_mode', horizontal=True)
        conditions = condition_controls('fc', fields=['season', 'workingday']+WEATHER_FIELDS).iloc[0].to_dict()
        # Une ligne Series mélange les types : reprendre les codes depuis les widgets.
        conditions.update(season=st.session_state['fc_season'], hr=0, workingday=st.session_state['fc_working'],
                          weathersit=st.session_state['fc_weather'])
        st.button('Reset', key='fc_reset', on_click=reset)
    with description:
        section('01', 'Choose your day', 'Start with constant weather, then explore hourly assumptions.')
        stat_cards([('Coverage','24 hours','00:00–23:00, one complete batch'),
                    ('Model','V2','Saved coefficients; no live weather')])
        st.markdown('**Simple:** weather stays constant; only the hour changes.\n\n'
                    '**Advanced:** edit weather for each hour. Season and day type remain common to the day.\n\n'
                    '**Units:** temperature and wind stay normalized. Humidity sliders use %, '
                    'but the editable table uses **hum in [0,1]**.\n\n'
                    '**Limits:** historical patterns from Washington D.C., 2011–2012; frequent underestimation at high demand.')
    observations = hourly_observations(conditions)
    if st.session_state['fc_mode'] == 'Advanced':
        section('02', 'Edit hourly weather', 'Double-click a cell to edit. Hour is fixed; season and day type stay common.')
        st.caption('24 fixed hours · hum uses [0,1]. All rows must be valid before any daily result is calculated.')
        st.button('Apply current weather to all hours', key='fc_apply', on_click=replace_weather)
        weather = st.data_editor(observations[['hr']+WEATHER_FIELDS],
            key='fc_weather_editor_'+str(st.session_state['fc_editor_version']), hide_index=True, width='stretch',
            num_rows='fixed', disabled=['hr'],
            column_config={'hr': st.column_config.NumberColumn('Hour', format='%02d:00'),
                'weathersit': st.column_config.NumberColumn('Weather code', min_value=1, max_value=4, step=1, required=True),
                'temp': st.column_config.NumberColumn('temp · normalized', min_value=0., max_value=1., required=True),
                'hum': st.column_config.NumberColumn('hum · fraction [0,1]', help='For 60% humidity, enter 0.60.', min_value=0., max_value=1., required=True),
                'windspeed': st.column_config.NumberColumn('windspeed · normalized', min_value=0., max_value=1., required=True)})
        observations = hourly_observations(conditions, weather)
    signature = input_signature(observations, model.fingerprint, st.session_state['fc_mode'])
    if st.button('Generate 24h Forecast', key='fc_generate', type='primary', width='stretch'):
        st.session_state.pop('fc_result', None)
        st.session_state['fc_result'] = (signature, forecast_day(model, observations))
    saved = st.session_state.get('fc_result')
    if saved is None or saved[0] != signature:
        if saved is not None:
            st.session_state.pop('fc_result', None)
            st.info('Assumptions changed. The previous daily result and export have been cleared.')
        st.info('Select Generate 24h Forecast to estimate a complete day for the current assumptions.')
        return
    forecast = saved[1]
    section('03', 'Your conditional day', 'Continuous non-negative estimates; totals are calculated before display rounding.')
    metric_row([('Daily total', f'{forecast.total:,.2f}', 'Sum of 24 continuous non-negative estimates, before rounding.'),
                ('Hourly mean', f'{forecast.mean:.2f}', 'Daily total divided by 24.'),
                ('Peak hour', f'{forecast.peak_hour:02d}:00', 'Earliest hour if multiple hours share the same maximum.')])
    metric_row([('Maximum hourly rentals', f'{forecast.peak:.2f}', 'Maximum continuous non-negative estimate.'),
                ('Minimum hour', f'{forecast.minimum_hour:02d}:00', 'Earliest hour if tied; see the table for its value.'),
                ('Clipped hours', str(forecast.clipped_hours), 'Hours whose negative raw prediction was set to zero.')])
    figure = px.line(forecast.table, x='hr', y='prediction_nonnegative', markers=True,
        hover_data=['prediction_raw'], labels={'hr': 'Hour', 'prediction_nonnegative': 'Estimated rentals'},
        title='24-hour conditional estimate · saved V2 model')
    figure.update_xaxes(tickmode='array', tickvals=list(range(0, 24, 2)), range=[0, 23])
    figure.update_traces(line={'color':'#2563EB','width':3},fill='tozeroy',fillcolor='rgba(37,99,235,0.08)')
    figure.add_vline(x=forecast.peak_hour,line_dash='dot',line_color='#0D9488',
                     annotation_text=f'Peak {forecast.peak_hour:02d}:00')
    chart(figure, 'fc_chart', 'One batch prediction, hours 00:00–23:00. Non-negative continuous estimates; no confidence interval is inferred.')
    st.caption(f'Minimum hourly estimate: {forecast.minimum:.2f}. Ties for maximum or minimum select the earliest hour. '
               'All totals use continuous estimates, not the rounded display_count column.')
    st.subheader('Hourly estimates')
    st.dataframe(forecast.table[['hr','prediction_nonnegative','prediction_raw','display_count']], hide_index=True, width='stretch',
        column_config={'hr':st.column_config.NumberColumn('Hour',format='%02d:00'),
                       'prediction_nonnegative':st.column_config.NumberColumn('Estimated rentals',format='%.2f'),
                       'prediction_raw':st.column_config.NumberColumn('Raw output',format='%.2f'),
                       'display_count':st.column_config.NumberColumn('Display count')})
    with st.expander('All 24 input conditions and outputs'):
        st.dataframe(forecast.table, hide_index=True, width='stretch')
    for alert in forecast.prediction.warnings:
        hours = ', '.join(f'{hour:02d}:00' for hour in alert['rows'])
        st.warning(alert['message']+' Affected hours: '+hours)
    st.download_button('Download 24h CSV', export_csv(forecast.table), 'conditional_24h_forecast.csv', 'text/csv', key='fc_csv')


render()
