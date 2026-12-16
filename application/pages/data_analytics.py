"""Graphiques descriptifs interactifs ; aucune sélection ou réévaluation du modèle."""
import pandas as pd
import plotly.express as px
import streamlit as st

from application.components.charts import chart, hourly_profile, TEAL, BLUE
from application.components.layout import guarded_page, metric_row, page_header
from application.services.cache import get_training


@guarded_page
def render():
    train = get_training()
    page_header('TRAINING DATA / ANALYTICS','Find patterns. Keep their limits in view.',
        'Interactive descriptive charts from training observations only. Associations do not establish causality.')
    with st.container(border=True):
        left,right = st.columns(2)
        seasons = left.multiselect('Season codes',[1,2,3,4],default=[1,2,3,4],key='a_seasons')
        day = right.selectbox('Day type',['All training days','Working days','Non-working days'],key='a_day')
    frame = train[train.season.isin(seasons)].copy()
    if day != 'All training days':
        frame = frame[frame.workingday == (1 if day == 'Working days' else 0)]
    if frame.empty:
        st.info('No training observations match these filters. Select at least one season.')
        return
    metric_row([('Filtered train rows',f'{len(frame):,}','Only the selected training observations.'),
        ('Mean hourly rentals',f'{frame.cnt.mean():.1f}','Arithmetic mean of cnt within the current training filter.'),
        ('Median hourly rentals',f'{frame.cnt.median():.1f}','Median of cnt within the current training filter.')])
    st.caption(f'Train only · {frame.dteday.min():%d %b %Y}–{frame.dteday.max():%d %b %Y}. Filters do not retrain or change the saved model.')
    analysis = st.radio('Analysis section', ['Demand patterns','Time analysis','Weather analysis','Feature relationships'], horizontal=True, key='a_section')
    if analysis == 'Demand patterns':
        st.subheader('Demand patterns')
        st.caption('Understand the distribution and the typical working-day rhythm.')
        left,right = st.columns(2)
        with left:
            chart(px.histogram(frame,x='cnt',nbins=45,color_discrete_sequence=[TEAL],
                labels={'cnt':'Observed hourly rentals'},title='Distribution of demand · train'),'analytics_distribution',
                'Observed rows only; absent hours are not replaced with zero demand.')
        with right:
            chart(hourly_profile(frame),'analytics_profiles','Train · workingday=1 excludes weekends and public holidays in the historical dataset.')
    if analysis == 'Time analysis':
        st.subheader('Time analysis')
        st.caption('Compare observed means across hours, weekdays and original season codes.')
        left,right = st.columns(2)
        with left:
            profile = frame.groupby(['weekday','hr']).cnt.mean().unstack('hr').reindex(index=range(7),columns=range(24))
            figure = px.imshow(profile,labels={'x':'Hour','y':'Weekday code','color':'Mean rentals'},aspect='auto',
                color_continuous_scale='Teal',title='Hour × weekday · train')
            figure.update_yaxes(tickvals=list(range(7)),ticktext=['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])
            chart(figure,'analytics_heatmap','Weekday labels are empirically verified. Missing groups remain blank; hover for observed means.')
        with right:
            seasonal = frame.groupby('season',as_index=False).agg(mean_cnt=('cnt','mean'),n=('cnt','size'))
            chart(px.bar(seasonal,x='season',y='mean_cnt',custom_data=['n'],text='n',color_discrete_sequence=[BLUE],
                labels={'season':'Original season code','mean_cnt':'Mean hourly rentals'},title='Seasonal patterns · train'),
                'analytics_seasons','Numbers on bars are group sizes. Season names are intentionally not asserted as confirmed labels.')
    if analysis == 'Weather analysis':
        st.subheader('Weather analysis')
        st.caption('Group sizes matter: the rarest weather categories have little support.')
        left,right = st.columns(2)
        with left:
            frequency = frame.weathersit.value_counts().reindex([1,2,3,4],fill_value=0).rename_axis('Weather code').reset_index(name='Observations')
            chart(px.bar(frequency,x='Weather code',y='Observations',text='Observations',color_discrete_sequence=[TEAL],title='Weather frequency · train'),
                'analytics_weather_frequency','A zero count means no observations in this filter. Category 4 is extremely rare.')
        with right:
            chart(px.box(frame,x='weathersit',y='cnt',points=False,color_discrete_sequence=[BLUE],
                labels={'weathersit':'Weather code','cnt':'Observed hourly rentals'},title='Weather and demand · train'),
                'analytics_weather_demand','Observed association, not a causal effect. Weather frequency at left supplies the group sizes.')
    if analysis == 'Feature relationships':
        st.subheader('Feature relationships')
        st.caption('Explore normalized measurements. Associations do not establish causality.')
        variable = st.selectbox('Normalized weather feature',['temp','hum','windspeed'],key='a_weather_feature')
        sample = frame.sample(n=min(1500,len(frame)),random_state=8)
        left,right = st.columns(2)
        with left:
            chart(px.scatter(sample,x=variable,y='cnt',opacity=.35,color_discrete_sequence=[TEAL],
                labels={variable:variable+' (normalized)','cnt':'Observed hourly rentals'},title='Weather relationship · train'),
                'analytics_weather_scatter',f'Display sample: {len(sample):,} training rows, fixed seed. Temperature and wind physical units are not inferred.')
        with right:
            chart(px.scatter(sample,x='temp',y='atemp',opacity=.35,color_discrete_sequence=[BLUE],
                title='temp vs atemp · train',labels={'temp':'temp (normalized)','atemp':'atemp (normalized)'}),
                'analytics_temperature',f'Display sample: {len(sample):,} rows. Pearson correlation on all filtered train rows: {frame.temp.corr(frame.atemp):.3f}. No Celsius conversion.')
        numeric = frame[['cnt','hr','temp','atemp','hum','windspeed']].corr()
        chart(px.imshow(numeric,zmin=-1,zmax=1,color_continuous_scale='RdBu_r',text_auto='.2f',aspect='auto',
            title='Quantitative correlations · train'), 'analytics_correlation',
            f'Pearson correlations on all {len(frame):,} filtered train rows. Category codes are excluded; correlation is not causation.',height=440)


render()
