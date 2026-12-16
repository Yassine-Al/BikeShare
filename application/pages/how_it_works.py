"""Pédagogie interactive ; exemples synthétiques clairement séparés du modèle réel."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from application.components.charts import chart, TEAL, ORANGE, BLUE
from application.components.layout import guarded_page, page_header, pipeline, section
from application.services.demo import gradient_demo
from application.services.inference import ROOT

LESSONS = {
    'Dataset': 'Each observed hour pairs seven conditions with cnt. Only train supplies exploratory statistics; casual and registered are excluded from model inputs.',
    'Preprocessing': 'The saved train-only means, scales, category references and hour interactions turn seven conditions into 56 ordered V2 features.',
    'Linear regression': 'NumPy calculates Xw + b using the saved coefficients. No estimator is fitted when you open a page or request a prediction.',
    'Gradient descent': 'During the archived training run, analytical gradients updated all coefficients simultaneously. The interactive simulator below is synthetic.',
    'Prediction': 'The same preprocessing runs at inference. Raw output is retained; max(0, raw) supplies the non-negative estimate. Only the displayed count is rounded.'
}
VIDEOS = {
    'Linear regression · 20 s': ('01_linear_regression.mp4', 'Synthetic regression example; the formula generalizes to the real model.'),
    'Mean squared error · 25 s': ('02_mean_squared_error.mp4', 'Synthetic residuals illustrate the MSE convention without a factor 1/2.'),
    'Gradient descent · 35 s': ('03_gradient_descent.mp4', 'Synthetic gradient trajectory; no BikeShare model is retrained.'),
    'Real V1 / V2 convergence · 30 s': ('04_model_convergence.mp4', 'Real archived training histories for V1 and V2, with their original stopping criteria.')
}


@guarded_page
def render():
    page_header('LEARN / HOW IT WORKS','A model you can understand.',
        'Follow the path from observed rentals to a linear prediction, then try a clearly labelled synthetic gradient descent.')
    pipeline()
    lesson = st.radio('Explore the pipeline', list(LESSONS), horizontal=True, key='learn_step')
    st.info(LESSONS[lesson])
    left,right = st.columns(2)
    with left:
        st.subheader('Learn from examples')
        st.markdown('In **supervised learning**, each training hour pairs known conditions with an observed target: **cnt**, hourly rentals. '
            'The model learns coefficients that reduce prediction errors.')
        st.latex(r'\hat y = wx+b')
        st.caption('Simple regression: one input, a slope w and a bias b.')
        st.latex(r'\hat y_i = \sum_{j=1}^{n}w_jx_{ij}+b \quad\Longleftrightarrow\quad \hat y=Xw+b')
        st.caption('Multiple regression: X is (m,n), w is (n,), y is (m,), b is scalar. This project implements the calculations with NumPy.')
    with right:
        st.subheader('Seven inputs become features')
        st.markdown('**One-Hot Encoding** represents a category with 0/1 indicators, leaving a reference category out. '
            '**Standardisation** centres numerical values using the training mean and population standard deviation.')
        st.latex(r'z_j=\frac{x_j-\mu_{j,\mathrm{train}}}{\sigma_{j,\mathrm{train}}}')
        st.markdown('**V1 · 11 features:** numerical hour, season/weather indicators and scaled weather values.\n\n'
            '**V2 · 56 features:** hour indicators and hour × workingday interactions, plus the same source conditions.')
        st.caption('Interactions change the input representation; the model remains linear in its coefficients.')
    with st.expander('MSE, analytical gradients and simultaneous updates',expanded=True):
        st.latex(r'e=Xw+b-y,\qquad J(w,b)=\frac1m\sum_{i=1}^{m}e_i^2')
        st.latex(r'dw=\frac2mX^\top e,\qquad db=\frac2m\sum_i e_i')
        st.latex(r'w\leftarrow w-\alpha\,dw,\qquad b\leftarrow b-\alpha\,db')
        st.caption('MSE has no factor 1/2, so the gradients contain 2. Both gradients use the same previous parameters. Batch descent uses every training row.')
    st.subheader('Try gradient descent · synthetic example')
    st.info('Synthetic function J(θ) = (θ − 3)². This demonstration never changes or retrains the saved BikeShare model.')
    left,right = st.columns(2)
    alpha = left.slider('Learning rate α',.02,1.2,.2,.02,key='demo_alpha')
    iterations = right.slider('Iterations',1,80,20,key='demo_iterations')
    result = gradient_demo(alpha,iterations)
    left,right = st.columns(2)
    with left:
        grid = np.linspace(-6,8,240)
        figure = go.Figure(go.Scatter(x=grid,y=(grid-3)**2,name='Synthetic cost',line_color=BLUE))
        visible = (result['parameters'] >= -6) & (result['parameters'] <= 8)
        figure.add_scatter(x=result['parameters'][visible],y=result['costs'][visible],mode='lines+markers',
            name='Descent path',line_color=ORANGE)
        figure.add_scatter(x=[3],y=[0],mode='markers',name='Known minimum',marker={'color':TEAL,'size':12})
        figure.update_layout(title='Synthetic cost and parameter trajectory',xaxis_title='Parameter θ',yaxis_title='J(θ)')
        chart(figure,'demo_trajectory','Trajectory display range: θ in [−6,8]. States outside this range remain in the cost history.')
    with right:
        figure = go.Figure(go.Scatter(x=np.arange(len(result['costs'])),y=np.maximum(result['costs'],1e-15),mode='lines+markers',line_color=TEAL))
        figure.update_layout(title='Synthetic cost by accepted update',xaxis_title='Updates',yaxis_title='J(θ) · log scale',yaxis_type='log')
        chart(figure,'demo_cost','Log display floor 1e−15; the underlying costs are unchanged.')
    if alpha >= 1:
        st.warning('For this synthetic function, stable convergence requires 0 < α < 1. At α=1 the path can oscillate; above 1 it diverges. A growth guard can stop the demo.')
    else:
        st.success(f'{len(result["costs"])-1} updates · final synthetic cost {result["costs"][-1]:.6g}. Small cost changes alone do not prove convergence.')
    st.subheader('Prevent data leakage')
    st.markdown('**Chronological split:** later observations stay out of training.\n\n'
        '**Train-only preprocessing:** means, scales and categories are learned on train and then reused unchanged.\n\n'
        '**Exclude target components:** casual + registered = cnt, so those two columns are never model inputs.\n\n'
        '**Validation selects, test describes:** V2 and the non-negative output policy were locked before the final test. No refit on train + validation.')
    st.caption('The principal model is developed from scratch with NumPy. sklearn was used only for independent numerical references and checks.')
    section('05', 'Watch the mathematics', 'The original phase 10 animations, rendered locally in Full HD. Playback starts only when you press play.')
    video = st.selectbox('Choose an animation', list(VIDEOS), key='learn_video')
    filename, description = VIDEOS[video]
    path = ROOT/'video/animations'/filename
    if path.is_file():
        st.video(str(path), autoplay=False, loop=False, alt=video+'. '+description)
        st.caption(description+' Silent video · 1920 × 1080 · 30 FPS · local MP4.')
    else:
        st.warning('This validated video is missing locally. Restore video/animations from the project delivery.')


render()
