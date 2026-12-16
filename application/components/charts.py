"""Identité Plotly centralisée, infobulles et libellés de provenance explicites."""
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from textwrap import wrap

NAVY, BLUE, TEAL, ORANGE = '#0F172A', '#2563EB', '#0D9488', '#F59E0B'
COLORS = [TEAL, BLUE, ORANGE, '#64748B', '#7C3AED']


def chart(figure, key, caption=None, height=350):
    # Les titres courts sur plusieurs lignes restent lisibles dans une carte étroite.
    title = figure.layout.title.text or ''
    lines = wrap(title, width=36) or ['']
    figure.update_layout(template='plotly_white', font={'family':'Arial, sans-serif','color':NAVY,'size':13},
        colorway=COLORS, paper_bgcolor='white', plot_bgcolor='white', height=height,
        margin={'l':20,'r':20,'t':50+18*len(lines),'b':55}, legend={'orientation':'h','y':-.22,'x':0},
        title={'text':'<br>'.join(lines),'x':0,'xanchor':'left','font':{'size':15}},
        hoverlabel={'bgcolor':'#0F172A','font_color':'white'})
    figure.update_xaxes(showgrid=False, automargin=True)
    figure.update_yaxes(gridcolor='#E2E8F0', automargin=True)
    st.plotly_chart(figure, width='stretch', key=key, config={'displaylogo':False},
        alt=caption or 'Interactive chart using the partition identified in the chart title.')
    if caption:
        st.caption(caption)


def hourly_profile(frame):
    profile = frame.groupby(['hr','workingday'],as_index=False).agg(mean_cnt=('cnt','mean'), n=('cnt','size'))
    profile['Day type'] = profile['workingday'].map({0:'Non-working day',1:'Working day'})
    return px.line(profile,x='hr',y='mean_cnt',color='Day type',line_dash='Day type',markers=True,
        color_discrete_sequence=[BLUE,TEAL],custom_data=['n'],
        labels={'hr':'Hour','mean_cnt':'Mean hourly rentals'},title='Observed hourly profiles · train').update_traces(
            hovertemplate='Hour %{x}<br>Mean rentals %{y:.1f}<br>Observations %{customdata[0]}<extra>%{fullData.name}</extra>')
