"""Rapports figés et diagnostics enregistrés ; aucune nouvelle évaluation métier."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from application.components.layout import guarded_page, metric_row, page_header, policy_selector, section
from application.components.charts import chart, TEAL, BLUE, ORANGE
from application.services.cache import get_reports, get_test_predictions


@guarded_page
def render():
    reports = get_reports()
    training, evaluation = reports['training'], reports['evaluation']
    selected = evaluation['selected_model_before_test']
    page_header('FROZEN EVALUATION / MODEL PERFORMANCE','Evidence before expectations.',
        'Compare the saved models and inspect their errors. Nothing on this page retrains or selects a model.')
    left,right = st.columns(2)
    partition = left.selectbox('Evaluation partition',['test','validation','train'],format_func=str.title,key='perf_partition')
    with right:
        policy = policy_selector('perf_policy')
    comparisons = evaluation['comparisons'] if partition == 'test' else {name:row[partition] for name,row in training['comparisons'].items()}
    scores = comparisons[selected][policy]
    metric_row([(f'{partition.title()} MAE',f'{scores["mae"]:.2f}','Mean absolute error, rentals/hour; lower is better.'),
        (f'{partition.title()} RMSE',f'{scores["rmse"]:.2f}','Root mean squared error, rentals/hour.'),
        (f'{partition.title()} R²',f'{scores["r2"]:.3f}','Explained variation relative to this partition mean; not classification accuracy.')])
    st.caption(f'Saved results · {comparisons[selected]["n"]:,} observations · output: {policy.replace("_"," ")} · no display rounding in metrics.')
    with st.expander('What do MAE, MSE, RMSE and R² mean?'):
        st.markdown('**MAE:** average absolute error, in rentals per hour. Lower is better.\n\n'
                    '**MSE:** average squared error, in squared rentals. Large errors weigh more.\n\n'
                    '**RMSE:** square root of MSE, back in rentals per hour. Lower is better.\n\n'
                    '**R²:** performance relative to predicting this partition’s mean. '
                    '1 is perfect, 0 matches that reference and negative values are possible. '
                    'It is not a percentage of correct predictions.')
        st.write(f'Current {partition} MSE: {scores["mse"]:,.4f} squared rentals.')
    st.info(f'{selected} was selected before test using raw validation MAE: '
        f'{training["comparisons"]["V2"]["validation"]["raw"]["mae"]:.4f} for V2 vs '
        f'{training["comparisons"]["V1"]["validation"]["raw"]["mae"]:.4f} for V1. No train + validation refit.')
    comparison_tab,convergence_tab,residual_tab,details_tab = st.tabs(['Comparison','Convergence','Residuals','Model details'])
    with comparison_tab:
        table = pd.DataFrame([{'Model':name,**entry[policy],'Negative raw predictions':entry['negative_count']} for name,entry in comparisons.items()])
        st.dataframe(table,hide_index=True,width='stretch')
        chart(px.bar(table,x='Model',y='mae',color='Model',text_auto='.2f',
            title=f'MAE comparison · {partition} · {policy.replace("_"," ")}',labels={'mae':'MAE (rentals/hour)'}),
            'performance_comparison','Mean Baseline uses the training mean. sklearn references are numerical checks, not the principal model.')
        outputs = pd.DataFrame([{'Output':name,**comparisons[selected][name]} for name in ['raw','non_negative']])
        st.subheader('Keep both output policies visible')
        st.dataframe(outputs,hide_index=True,width='stretch')
        st.caption('Non-negative = max(0, raw). The policy was fixed on validation. Differences here do not trigger a new choice.')
    with convergence_tab:
        figure = go.Figure()
        for variant,color in [('V1',ORANGE),('V2',TEAL)]:
            entry = training['variants'][variant]
            trial = entry['trials'][entry['selected_trial_index']]
            values = np.array(trial['loss_history'])
            reference = training['comparisons']['sklearn_'+variant]['train']['raw']['mse']
            indices = np.unique(np.linspace(0,len(values)-1,min(1000,len(values))).astype(int))
            figure.add_scatter(x=indices,y=np.maximum(values[indices]-reference,1e-12),mode='lines',name=variant,line_color=color)
        figure.update_layout(title='Selected training runs · excess MSE above sklearn',yaxis_type='log',
            xaxis_title='Accepted updates (0 = initialization)',yaxis_title='Train MSE − sklearn train MSE')
        chart(figure,'performance_convergence','Up to 1,000 actual history points per curve. Full histories remain in training_summary.json; display floor 1e−12.')
        timing = pd.DataFrame([{'Model':name,'Seconds':entry['training_seconds']} for name,entry in training['comparisons'].items()])
        chart(px.bar(timing,x='Model',y='Seconds',text_auto='.3f',title='Recorded training times',color_discrete_sequence=[BLUE]),
            'performance_timing','Elapsed fit time on the original machine, excluding data loading. These are not portable speed guarantees.')
        trials = []
        for variant,entry in training['variants'].items():
            for trial in entry['trials']:
                trials.append({'Model':variant,'Rate factor / L':trial['factor_over_L'],'Learning rate':trial['hyperparameters']['learning_rate'],
                    'Max iterations':trial['hyperparameters']['max_iterations'],'Actual iterations':trial['iterations'],
                    'Final gradient norm':trial['final_gradient_norm'],'Converged':trial['converged'],'Stop':trial['stop_reason'],
                    'Seconds':trial['training_seconds']})
        st.dataframe(pd.DataFrame(trials),hide_index=True,width='stretch')
        st.caption('A max_iterations stop is not convergence. The selected runs use ||[dw, db]||₂ ≤ 0.001; the 0.5/L trials reached their budget.')
    with residual_tab:
        if partition != 'test':
            st.info('Detailed prediction series were archived for the final test only. Select Test to inspect the saved residuals; no missing train/validation series is fabricated.')
        else:
            frame = get_test_predictions()
            values = frame['prediction_'+selected].to_numpy()
            values = values if policy == 'raw' else np.maximum(0,values)
            display = pd.DataFrame({'Observed rentals':frame['cnt'],'Predicted rentals':values,
                'Residual':frame['cnt']-values,'Hour':frame['hr']})
            left,right = st.columns(2)
            with left:
                figure = px.scatter(display,x='Observed rentals',y='Predicted rentals',opacity=.28,
                    color_discrete_sequence=[TEAL],title=f'Observed vs predicted · test · {policy}')
                bounds = [min(0,float(values.min())),max(float(frame.cnt.max()),float(values.max()))]
                figure.add_scatter(x=bounds,y=bounds,mode='lines',name='Perfect prediction',line={'dash':'dash','color':ORANGE})
                chart(figure,'performance_scatter','Frozen final test series. The diagonal represents perfect prediction.')
            with right:
                chart(px.histogram(display,x='Residual',nbins=45,color_discrete_sequence=[BLUE],
                    title=f'Residual distribution · test · {policy}'),'performance_residual_hist',
                    'Residual = observed − predicted. Positive values mean underestimation.')
            chart(px.scatter(display,x='Predicted rentals',y='Residual',opacity=.3,color_discrete_sequence=[TEAL],
                title=f'Residuals vs predictions · test · {policy}'),'performance_residual_scatter',
                'Structured residuals indicate limitations; they do not justify post-test tuning.')
            hourly = pd.DataFrame([{'Hour':group['group'],'MAE':group['metrics'][policy]['mae'],'Observations':group['n']}
                for group in evaluation['selected_model_error_diagnostics_test']['hour']])
            chart(px.bar(hourly,x='Hour',y='MAE',custom_data=['Observations'],text='Observations',
                color_discrete_sequence=[TEAL],title=f'MAE by hour · test · {policy}'),
                'performance_hourly_mae','Bar labels are observation counts. Groups use the saved evaluation report.')
    with details_tab:
        metadata = pd.DataFrame([{'Model':variant,'Features':len(entry['feature_names']),
            'Learning rate':entry['hyperparameters']['learning_rate'],'Gradient tolerance':entry['hyperparameters']['tolerance'],
            'Hessian condition number':entry['conditioning_train_only']['hessian_condition_number'],
            'Train MSE gap to sklearn':entry['sklearn_training_mse_gap'],
            'Max coefficient gap to sklearn':entry['sklearn_max_parameter_difference']} for variant,entry in training['variants'].items()])
        st.dataframe(metadata,hide_index=True,width='stretch')
        st.dataframe(pd.DataFrame(evaluation['sklearn_numerical_comparison_test']).T,width='stretch')
        st.caption('The largest coefficient gaps concern weather category 4, with only three training rows. A small MSE gap does not imply identical rare-category coefficients.')
        diagnostics = evaluation['selected_model_error_diagnostics_test']
        st.warning(f'Test raw residual mean: +{diagnostics["mean_residual"]:.2f} rentals/hour. '
            f'{diagnostics["underestimates"]:,} underestimates and {diagnostics["overestimates"]:,} overestimates. High demand is frequently underestimated.')
        st.markdown('**Scientific limits**\n\n'
            '- Historical Washington D.C. data from 2011–2012; temporal drift and transfer to other cities are unvalidated.\n'
            '- Linear features and limited interactions cannot capture every demand pattern.\n'
            '- Extreme weather has very little training support and no category-4 test observations.\n'
            '- The 165 absent hours were not filled with invented zero demand.\n'
            '- Observed rentals do not measure unmet demand or stockouts.\n'
            '- Temperature formulas, the physical wind unit and the time zone are not fully confirmed.')


render()
