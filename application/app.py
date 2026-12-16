"""Point d'entrée Streamlit ; navigation native et cache des artefacts vérifiés."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

import streamlit as st
from application.components.layout import apply_styles
from application.services.cache import get_model, get_reports
from application.services.inference import ArtifactError

st.set_page_config(page_title='BikeShare Demand AI',page_icon='🚲',layout='wide',initial_sidebar_state='expanded')
apply_styles()
st.logo(str(ROOT/'application/assets/logo.svg'), size='large',
        icon_image=str(ROOT/'application/assets/icon.svg'))
with st.sidebar:
    st.html('<div class="bs-brand-sub">Intelligent Bike Rental Prediction</div>')

navigation = st.navigation({
    'Explore': [
        st.Page('pages/overview.py', title='Overview', icon=':material/dashboard:', default=True),
        st.Page('pages/data_explorer.py', title='Data Explorer', icon=':material/table_view:', url_path='data-explorer'),
        st.Page('pages/data_analytics.py', title='Data Analytics', icon=':material/query_stats:', url_path='data-analytics')],
    'Predict': [
        st.Page('pages/demand_prediction.py', title='Demand Prediction', icon=':material/pedal_bike:', url_path='demand-prediction'),
        st.Page('pages/scenario_comparison.py', title='Scenario Comparison', icon=':material/compare_arrows:', url_path='scenario-comparison'),
        st.Page('pages/forecast.py', title='24h Forecast', icon=':material/schedule:', url_path='24h-forecast')],
    'Understand': [
        st.Page('pages/model_performance.py', title='Model Performance', icon=':material/monitoring:', url_path='model-performance'),
        st.Page('pages/how_it_works.py', title='How It Works', icon=':material/school:', url_path='how-it-works')]
}, position='sidebar', expanded=True)
try:
    model = get_model()
    get_reports()
except ArtifactError as error:
    st.error(str(error))
    st.info('Restore the validated local model and report files, then refresh this page.')
    st.stop()
with st.sidebar:
    st.divider()
    st.badge('V2 · NumPy model',color='green')
    st.html('<p class="bs-side-note">7 source inputs · 56 features<br>Local inference · saved model<br><br>Historical data, 2011–2012.<br>Estimates are not a guarantee of future demand.</p>')
navigation.run()
