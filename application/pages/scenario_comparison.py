"""Deux hypothèses indépendantes ou un contraste sur une seule variable."""
import pandas as pd
import plotly.express as px
import streamlit as st

from application.components.charts import BLUE, TEAL, chart
from application.components.conditions import condition_controls, current_conditions, set_conditions
from application.components.layout import guarded_page, metric_row, page_header, section
from application.services.advanced import PRESETS, compare_scenarios, export_csv, input_signature
from application.services.cache import get_model
from src.preprocessing import SOURCE_FEATURES


def apply_preset(prefix):
    set_conditions(prefix, PRESETS[st.session_state[prefix+'_preset']])


def reset():
    names = list(PRESETS)
    for prefix, name in [('sc_a', names[0]), ('sc_b', names[1])]:
        set_conditions(prefix, PRESETS[name])
        st.session_state[prefix+'_preset'] = name
    st.session_state['sc_mode'] = 'Independent scenarios'
    st.session_state['sc_variable'] = 'weathersit'
    st.session_state.pop('sc_result', None)


def copy_a():
    set_conditions('sc_b', current_conditions('sc_a'))


def swap():
    first, second = current_conditions('sc_a'), current_conditions('sc_b')
    if st.session_state['sc_mode'] == 'Change one variable':
        field = st.session_state['sc_variable']
        second = {**first, field: second[field]}
    set_conditions('sc_a', second)
    set_conditions('sc_b', first)


@guarded_page
def render():
    model = get_model()
    if 'sc_mode' not in st.session_state:
        reset()
    page_header('EXPLORE / SCENARIOS', 'Two scenarios. One transparent model.',
        'Compare conditional estimates from saved V2 coefficients. Differences are model associations, not demonstrated causal effects.')
    st.radio('Comparison mode', ['Independent scenarios', 'Change one variable'], key='sc_mode', horizontal=True)
    single = st.session_state['sc_mode'] == 'Change one variable'
    field = st.selectbox('Variable to change', SOURCE_FEATURES, key='sc_variable') if single else None
    actions = st.columns(3)
    actions[0].button('Copy A to B', key='sc_copy', on_click=copy_a, width='stretch')
    actions[1].button('Swap A and B', key='sc_swap', on_click=swap, width='stretch')
    actions[2].button('Reset', key='sc_reset', on_click=reset, width='stretch')
    left, right = st.columns(2, gap='large')
    with left.container(border=True):
        st.subheader('Scenario A · reference')
        st.selectbox('Load preset A', list(PRESETS), key='sc_a_preset', on_change=apply_preset, args=('sc_a',))
        first = condition_controls('sc_a')
    with right.container(border=True):
        st.subheader('Scenario B · comparison')
        st.selectbox('Load preset B', list(PRESETS), key='sc_b_preset', on_change=apply_preset, args=('sc_b',))
        second = condition_controls('sc_b', fields=[field] if single else None)
        if single:
            value = second.at[0, field]
            second = first.copy()
            second[field] = value
            st.info(f'Only {field} differs. All other B conditions follow A; the table below shows the effective inputs.')
    observations = pd.concat([first, second], ignore_index=True)
    with st.expander('Preset assumptions · all seven inputs'):
        st.dataframe(pd.DataFrame.from_dict(PRESETS, orient='index')[SOURCE_FEATURES], width='stretch')
        st.caption('Illustrative hypotheses, not measured weather. “Sunny” uses code 1 (clear or partly cloudy). '
                   'Monday/Sunday would only be illustrative labels: V2 uses workingday, not weekday. '
                   'temp and windspeed use dataset scales; hum below is a fraction in [0,1].')
    conditions = observations.copy()
    conditions.insert(0, 'scenario', ['A', 'B'])
    st.caption('Current effective conditions · hum is normalized (0–1), not a percentage.')
    st.dataframe(conditions, hide_index=True, width='stretch')
    signature = input_signature(observations, model.fingerprint, st.session_state['sc_mode'])
    if st.button('Compare Scenarios', key='sc_compare', type='primary', width='stretch'):
        st.session_state.pop('sc_result', None)
        st.session_state['sc_result'] = (signature, compare_scenarios(model, first, second))
    saved = st.session_state.get('sc_result')
    if saved is None or saved[0] != signature:
        if saved is not None:
            st.session_state.pop('sc_result', None)
            st.info('Conditions changed. The previous comparison has been cleared.')
        st.info('Select Compare Scenarios to calculate results for the current conditions.')
        return
    comparison = saved[1]
    section('03', 'Your comparison', 'Both estimates use identical saved preprocessing and model coefficients.')
    a, b = comparison.prediction.display_count
    metric_row([('Scenario A', f'{a:,}', 'Rounded non-negative hourly estimate.'),
                ('Scenario B', f'{b:,}', 'Rounded non-negative hourly estimate.'),
                ('Absolute difference', f'{comparison.absolute_difference:.2f}', 'Absolute difference of continuous non-negative estimates.')])
    metric_row([('Change B − A', f'{comparison.difference:+.2f}', 'Continuous non-negative B minus A.'),
                ('Relative change vs A', 'Not defined' if comparison.relative_percent is None else f'{comparison.relative_percent:+.2f}%',
                 '100 × (B − A) / A, using non-negative estimates. Undefined when A is zero.')])
    direction = 'higher than' if comparison.difference > 0 else 'lower than' if comparison.difference < 0 else 'equal to'
    st.info(f'Scenario B is {direction} A by {comparison.absolute_difference:.2f} estimated rentals per hour. '
            'This is a model comparison, not a measured causal effect.')
    figure = px.bar(comparison.table, x='scenario', y='prediction_nonnegative', color='scenario',
                    color_discrete_map={'A': BLUE, 'B': TEAL}, text_auto='.2f',
                    hover_data=['prediction_raw'], labels={'prediction_nonnegative': 'Estimated hourly rentals'},
                    title='Conditional estimates · continuous non-negative output')
    chart(figure, 'sc_chart', 'The same saved V2 model is used for A and B. Differences do not demonstrate causal effects.')
    st.dataframe(comparison.table, hide_index=True, width='stretch')
    for alert in comparison.prediction.warnings:
        labels = ', '.join('AB'[row] for row in alert['rows'])
        st.warning(f'Scenario {labels}: '+alert['message'])
    st.download_button('Download comparison CSV', export_csv(comparison.table), 'scenario_comparison.csv', 'text/csv', key='sc_csv')
    st.caption('Raw and non-negative outputs are retained above and in CSV. Display counts use floor(value + 0.5). '
               'Historical Washington D.C. 2011–2012; high-demand underestimation remains a limitation.')


render()
