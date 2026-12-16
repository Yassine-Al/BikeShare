"""Vue d'ensemble : statistiques sourcées et métriques figées."""
import pandas as pd
import plotly.express as px
import streamlit as st
from base64 import b64encode

from application.components.layout import guarded_page, metric_row, page_header, policy_selector, section, stat_cards, pipeline
from application.components.charts import chart, hourly_profile, TEAL, ORANGE
from application.services.cache import get_reports, get_training
from application.services.inference import ROOT


@guarded_page
def render():
    reports, train = get_reports(), get_training()
    evaluation, split = reports['evaluation'], reports['split']
    page_header('BIKESHARE / OVERVIEW','Understand the rhythm of bike demand.',
        'Explore historical patterns, estimate hourly rentals and understand a transparent NumPy model.')
    # Une image SVG encodée reste visible dans st.html, contrairement au SVG inline.
    bike_data = b64encode((ROOT/'application/assets/bike.svg').read_bytes()).decode('ascii')
    bike = f'<img src="data:image/svg+xml;base64,{bike_data}" alt="Bicycle and an illustrative demand curve">'
    st.html('<section class="bs-hero"><div><span class="bs-pill">BUILT FROM SCRATCH · RUNS LOCALLY</span>'
        '<h2>From seven conditions<br>to one useful estimate.</h2><p>A linear model you can inspect. Historical data you can explore. '
        'Clear performance metrics, with the limits kept in view.</p></div>'+bike+'</section>')
    left,right = st.columns(2)
    left.page_link('pages/demand_prediction.py',label='Estimate one hour',icon=':material/pedal_bike:')
    right.page_link('pages/scenario_comparison.py',label='Compare two scenarios',icon=':material/compare_arrows:')
    stat_cards([('Historical records',f'{split["total_observations"]:,}','Full UCI hourly dataset; includes all three partitions.'),
        ('Source inputs','7','The saved prediction contract; encoded into 56 model features.'),
        ('Primary model',reports['registry']['principal_model'],'Selected on raw validation MAE, before test.'),
        ('Historical period','2011–2012','Washington D.C.; no guarantee for other places or periods.')])
    section('01','Model performance, with context','V2 · 56 transformed features · trained once, reused for every prediction.')
    policy = policy_selector('overview_policy')
    scores = evaluation['comparisons'][reports['registry']['principal_model']][policy]
    metric_row([('Test MAE',f'{scores["mae"]:.2f}','Mean absolute error, in rentals per hour. Lower is better.'),
        ('Test RMSE',f'{scores["rmse"]:.2f}','Root mean squared error, in rentals per hour. Sensitive to large errors.'),
        ('Test R²',f'{scores["r2"]:.3f}','Explained variation relative to the test mean; not a percentage of correct predictions.')])
    st.caption(f'Frozen final test · {evaluation["test_n"]:,} observations · {"raw predictions" if policy == "raw" else "max(0, raw), without rounding"}. Source: evaluation_summary.json.')
    left, right = st.columns([1,1.4])
    with left:
        comparison = pd.DataFrame([{'Model':v,'MAE':evaluation['comparisons'][v][policy]['mae']} for v in ['V1','V2']])
        figure = px.bar(comparison,x='Model',y='MAE',color='Model',color_discrete_map={'V1':ORANGE,'V2':TEAL},
            text_auto='.2f',title='V1 and V2 · final test')
        chart(figure,'overview_comparison',f'Output: {policy.replace("_"," ")}. Model selection used validation, not this test comparison.')
    with right:
        chart(hourly_profile(train),'overview_hourly','Train only · mean cnt by hour and workingday; hover to see group sizes.')
    section('02','A chronological evaluation','Train learns, validation selects, test describes the locked choice.')
    parts = pd.DataFrame([{'Partition':name.title(),'Records':entry['observations'],
        'Dates':entry['start_date']+' → '+entry['end_date']} for name,entry in split['partitions'].items()])
    left,right = st.columns([1.25,1])
    with left:
        st.dataframe(parts,hide_index=True,width='stretch')
        st.caption('Source: split_spec.json. Entire dates stay together. Preprocessing and coefficients were fitted on train only.')
    with right:
        st.markdown('**1 · Explore** training observations and their documented units.\n\n'
            '**2 · Transform** seven inputs using the saved training preprocessing.\n\n'
            '**3 · Predict** with 56 features and the locked NumPy coefficients.')
    section('03','From data to a local estimate','The same saved preprocessing is used during training and application inference.')
    pipeline()
    section('04','Choose your next step','Explore the evidence, try a scenario or look inside the mathematics.')
    pages = [
        ('overview', 'Overview', 'Start with the project and its frozen evaluation.'),
        ('data_explorer', 'Data Explorer', 'Filter and download training observations.'),
        ('data_analytics', 'Data Analytics', 'Explore historical training patterns.'),
        ('demand_prediction', 'Demand Prediction', 'Estimate one hour from manual conditions.'),
        ('scenario_comparison', 'Scenario Comparison', 'Compare two editable sets of conditions.'),
        ('forecast', '24h Forecast', 'Estimate a complete day under explicit weather assumptions.'),
        ('model_performance', 'Model Performance', 'Inspect evidence and model limitations.'),
        ('how_it_works', 'How It Works', 'Understand the math and a synthetic gradient descent.')]
    for start in range(0, len(pages), 2):
        for column, (path, label, description) in zip(st.columns(2), pages[start:start+2]):
            with column.container(border=True):
                st.page_link('pages/'+path+'.py', label=label)
                st.caption(description)


render()
