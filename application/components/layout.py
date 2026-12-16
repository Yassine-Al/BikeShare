"""Composants visuels communs ; aucun sélecteur CSS interne à Streamlit."""
from functools import wraps
from html import escape

import streamlit as st

from application.services.inference import ROOT, ArtifactError, InputError


def apply_styles():
    css = (ROOT/'application/assets/styles.css').read_text(encoding='utf-8')
    st.html('<style>'+css+'</style>')


def page_header(kicker, title, description):
    st.html(f'<div class="bs-kicker">{escape(kicker)}</div><h1 class="bs-title">{escape(title)}</h1><p class="bs-description">{escape(description)}</p>')


def footer():
    st.html('<div class="bs-footer">BikeShare Demand AI · UCI Bike Sharing · Historical estimates, Washington D.C. 2011–2012</div>')


def guarded_page(function):
    @wraps(function)
    def wrapped():
        try:
            function()
        except (ArtifactError, InputError) as error:
            st.error(str(error))
            st.info('Restore the validated local files or check the input fields. No fallback model or replacement data is used.')
        footer()
    return wrapped


def metric_row(items):
    columns = st.columns(len(items), gap='medium', wrap=True)
    for column, (label, value, help_text) in zip(columns, items):
        column.metric(label, value, help=help_text, border=True)


def section(number, title, description=''):
    """Un titre de section compact, avec description et HTML échappé."""
    st.html(f'<div class="bs-section"><span class="bs-section-mark">{escape(str(number))}</span>'
            f'<div><h2>{escape(title)}</h2><p>{escape(description)}</p></div></div>')


def stat_cards(items):
    """Cartes de contexte ; les résultats interactifs gardent st.metric natif."""
    cards = ''.join(f'<article class="bs-stat"><div class="bs-stat-label">{escape(label)}</div>'
                    f'<div class="bs-stat-value">{escape(str(value))}</div>'
                    f'<div class="bs-stat-detail">{escape(detail)}</div></article>'
                    for label, value, detail in items)
    st.html('<div class="bs-card-grid">'+cards+'</div>')


def pipeline():
    steps = [('Dataset','Historical hourly observations'), ('Preprocessing','Saved train-only transformations'),
             ('Linear regression','56 features, NumPy coefficients'), ('Gradient descent','Fitted before final evaluation'),
             ('Prediction','Local inference, explicit limits')]
    st.html('<div class="bs-pipeline">'+''.join(
        f'<div class="bs-step"><span>0{i}</span><b>{title}</b><span>{text}</span></div>'
        for i, (title, text) in enumerate(steps, 1))+'</div>')


def policy_selector(key):
    value = st.radio('Prediction output', ['Raw', 'Non-negative'], horizontal=True, key=key,
        help='Non-negative means max(0, raw). Metrics use continuous predictions, never display rounding.')
    return 'raw' if value == 'Raw' else 'non_negative'
