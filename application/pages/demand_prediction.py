"""Formulaire de sept sources ; sortie brute conservée et avertissements visibles."""
import streamlit as st

from application.components.layout import guarded_page, page_header
from application.components.conditions import condition_controls, set_conditions
from application.services.advanced import PRESETS, input_signature
from application.services.cache import get_model

DEFAULTS = {'p_season':1,'p_hr':8,'p_working':1,'p_weather':1,'p_temp':.5,'p_humidity':60.,'p_wind':.15}


def reset_inputs():
    for name,value in DEFAULTS.items():
        st.session_state[name] = value
    st.session_state.pop('prediction_result',None)
    st.session_state.pop('prediction_conditions',None)
    st.session_state.pop('prediction_fingerprint',None)
    st.session_state.pop('prediction_signature',None)
    st.session_state['p_preset'] = 'Custom conditions'


def load_preset():
    name = st.session_state['p_preset']
    if name in PRESETS:
        set_conditions('p', PRESETS[name])


@guarded_page
def render():
    model = get_model()
    if st.session_state.get('prediction_fingerprint') not in (None,model.fingerprint):
        reset_inputs()
    page_header('MODEL V2 / HOURLY ESTIMATE','What could demand look like?',
        'Set seven manual conditions for one hour. The saved NumPy model estimates observed rentals, not unmet demand.')
    for name,value in DEFAULTS.items():
        st.session_state.setdefault(name,value)
    form_column,result_column = st.columns([1.3,1],gap='large')
    with form_column:
        with st.container(border=True):
            st.selectbox('Start from a scenario', ['Custom conditions']+list(PRESETS),
                         key='p_preset', on_change=load_preset,
                         help='Illustrative starting assumptions. Every field remains editable.')
            observation = condition_controls('p')
            submitted = st.button('Predict Demand',type='primary',width='stretch',key='p_predict')
        st.button('Reset inputs',on_click=reset_inputs,key='p_reset')
    signature = input_signature(observation, model.fingerprint)
    if st.session_state.get('prediction_signature') not in (None, signature):
        st.session_state.pop('prediction_result',None)
        st.session_state.pop('prediction_conditions',None)
        st.info('Conditions changed. Select Predict Demand to update your estimate.')
    if submitted:
        result = model.predict(observation)
        st.session_state['prediction_result'] = result
        st.session_state['prediction_conditions'] = observation.to_dict('records')[0]
        st.session_state['prediction_fingerprint'] = model.fingerprint
        st.session_state['prediction_signature'] = signature
    with result_column:
        with st.container(border=True):
            st.subheader('Estimated hourly rentals')
            result = st.session_state.get('prediction_result')
            if result is None:
                st.metric('Your estimate','—',help='Submit the form to run the saved V2 model.')
                st.caption('Choose conditions, then select Predict Demand. No confidence score is inferred.')
            else:
                st.metric('Bikes for this hour',f'{result.display_count[0]:,}',border=True)
                st.caption(f'Continuous non-negative estimate: {result.prediction_nonnegative[0]:.2f}. Display rounding: floor(value + 0.5).')
                conditions = st.session_state['prediction_conditions']
                st.markdown(f'**Submitted conditions** · Season {conditions["season"]} · {conditions["hr"]:02d}:00 · '
                    f'{"Working day" if conditions["workingday"] else "Non-working day"} · Weather {conditions["weathersit"]}')
                st.caption(f'temp {conditions["temp"]:.2f} normalized · humidity {conditions["hum"]*100:.0f}% · wind {conditions["windspeed"]:.2f} normalized')
                st.badge(f'{result.model_name} · saved NumPy model', color='blue')
                st.caption(f'Model version: {result.model_version}. Editing a condition clears this result.')
                for warning in result.warnings:
                    st.warning(warning['message'])
                with st.expander('Technical details · raw output'):
                    st.write({'prediction_raw':float(result.prediction_raw[0]),'prediction_nonnegative':float(result.prediction_nonnegative[0]),
                        'model':result.model_name,'version':result.model_version,'transformed_features':len(model.metadata['feature_names'])})
                    st.caption('Raw output is retained. Clipping and display rounding never replace the frozen evaluation metrics.')
        st.info('Historical Washington D.C. patterns, 2011–2012. Frequent underestimation at high demand. New places, periods and extreme weather are not validated.')
        with st.expander('Read the input conventions'):
            st.markdown('**Season:** codes are unchanged; names are not treated as confirmed.\n\n'
                '**Temperature & wind:** normalized inputs only; physical-unit conversions are unconfirmed.\n\n'
                '**Humidity:** the percentage shown is divided by 100 before preprocessing.\n\n'
                '**Weather 4:** only three training observations, so predictions have very limited support.')


render()
