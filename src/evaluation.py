"""Évaluation descriptive des modèles verrouillés ; aucun entraînement ici."""
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

from scripts.validate_data_dictionary import strict_json_load
from src.linear_regression import LinearRegressionScratch
from src.preprocessing import BikeSharePreprocessor, SOURCE_FEATURES, json_bytes, write_reproducible
from src.training import (PreparedArtifacts, VARIANTS, load_selection, prediction_metrics,
    relative_improvement, sha256, utc_now)

LIMITATIONS = [
    'Modèle affine des features ; interactions limitées et profils saisonniers contraints.',
    'Données historiques Washington D.C. 2011–2012 ; dérive temporelle possible.',
    '165 créneaux absents non imputés ; observations disponibles seulement.',
    'Trois cas weathersit=4 sur train ne prouvent aucune généralisation ; catégories absentes non évaluables.',
    'Les locations observées ne mesurent pas la demande non satisfaite ni les ruptures de stock.',
    'Aucune garantie de généralisation à une autre ville ou période.',
    'Ambiguïtés documentaires des saisons/températures, unité du vent et fuseau non confirmé.']


def predict_observation(root, observation):
    """Chaîne future Streamlit : champs sources → état rechargé → sorties explicites."""
    root = Path(root)
    selection = load_selection(root)
    entry = selection['models'][selection['selected_model']]
    processor = BikeSharePreprocessor.load(root/entry['preprocessor']['path'])
    model = LinearRegressionScratch.load(root/entry['artifact']['path'])
    if not isinstance(observation, pd.DataFrame) or len(observation) != 1:
        raise ValueError('Fournir une seule observation sous forme de DataFrame')
    matrix = processor.transform(observation)
    raw = float(model.predict(matrix)[0])
    non_negative = max(0., raw)
    return {'model': selection['selected_model'], 'raw': raw, 'non_negative': non_negative,
        'display_integer': int(np.floor(non_negative+.5)), 'application_policy': selection['application_policy']}


def grouped_errors(y, prediction, values, categories):
    groups = []
    for category in categories:
        mask = np.asarray(values) == category
        n = int(mask.sum())
        if n:
            metric = prediction_metrics(y[mask], prediction[mask])
            mean_residual = float(np.mean(y[mask]-prediction[mask]))
        else:
            metric, mean_residual = None, None
        groups.append({'group': category, 'n': n, 'available': bool(n), 'metrics': metric,
            'mean_residual_raw': mean_residual})
    return groups


def error_diagnostics(partition, prediction, thresholds):
    y = partition.y
    residual = y-prediction
    low, high = thresholds
    demand = np.where(y <= low, 'low', np.where(y > high, 'high', 'middle'))
    return {'residual_definition': 'observed_minus_raw_prediction', 'n': len(y),
        'mean_residual': float(residual.mean()), 'median_residual': float(np.median(residual)),
        'std_residual_ddof0': float(residual.std()), 'mean_absolute_residual': float(np.mean(np.abs(residual))),
        'quantiles_residual_05_25_50_75_95': np.quantile(residual, [.05, .25, .5, .75, .95]).tolist(),
        'underestimates': int(np.sum(residual > 0)), 'overestimates': int(np.sum(residual < 0)),
        'exact_predictions': int(np.sum(residual == 0)),
        'hour': grouped_errors(y, prediction, partition.source['hr'], list(range(24))),
        'workingday': grouped_errors(y, prediction, partition.source['workingday'], [0, 1]),
        'weathersit': grouped_errors(y, prediction, partition.source['weathersit'], [1, 2, 3, 4]),
        'demand_thresholds_train_only': {'low_max_inclusive': low, 'high_min_exclusive': high},
        'demand': grouped_errors(y, prediction, demand, ['low', 'middle', 'high']),
        'interpretation': 'Descriptif uniquement ; aucun changement des modèles ou politiques après test.'}


def run_evaluation(root):
    """Une campagne finale ; une relance retourne le rapport vérifié sans recharger test."""
    root = Path(root).resolve()
    selection = load_selection(root)
    selection_path = root/'models/trained/selection_manifest.json'
    report_path = root/'reports/evaluation_summary.json'
    if report_path.exists():
        report = strict_json_load(report_path)
        if report['selection_manifest_sha256'] != sha256(selection_path):
            raise ValueError('Sélection modifiée après test')
        for name, expected in report['result_artifact_sha256'].items():
            if sha256(root/name) != expected:
                raise ValueError('Artefact de résultat modifié')
        return report
    receipt_path = root/'models/trained/evaluation_receipt.json'
    if receipt_path.exists():
        raise ValueError('Campagne déjà ouverte sans rapport final ; diagnostiquer sans nouvelle sélection')
    receipt = {'campaign_id': 'phase_7_final_test_001', 'created_before_test_load_utc': utc_now(),
        'selection_manifest_sha256': sha256(selection_path), 'selection_locked_at_utc': selection['locked_at_utc'],
        'status': 'STARTED_WITH_LOCKED_MODELS', 'model_list': selection['report_models']}
    write_reproducible(receipt_path, json_bytes(receipt))
    test_load_started = utc_now()
    artifacts = PreparedArtifacts(root)
    test = artifacts.load('test')
    training = strict_json_load(root/'reports/training_summary.json')
    baseline = strict_json_load(root/'models/trained/mean_baseline.json')
    predictions = {'Mean Baseline': np.full(len(test.y), baseline['mean'])}
    for variant in VARIANTS:
        model = LinearRegressionScratch.load(root/selection['models'][variant]['artifact']['path'])
        predictions[variant] = model.predict(test.X[variant])
        reference = strict_json_load(root/f'models/trained/sklearn_{variant.lower()}.json')
        weights = np.asarray(reference['weights'], dtype=float)
        if (reference['feature_names'] != model.feature_names_ or weights.shape != model.coef_.shape
                or not np.isfinite(weights).all() or not np.isfinite(reference['bias'])):
            raise ValueError('Référence sklearn incompatible')
        predictions[f'sklearn_{variant}'] = test.X[variant]@weights+reference['bias']
    scores = {name: prediction_metrics(test.y, predictions[name]) for name in selection['report_models']}
    selected = selection['selected_model']
    diagnostics = error_diagnostics(test, predictions[selected], selection['demand_thresholds_train_only'])
    comparison = {v: {'max_prediction_difference': float(np.max(np.abs(predictions[v]-predictions[f'sklearn_{v}']))),
        'raw_mse_gap': scores[v]['raw']['mse']-scores[f'sklearn_{v}']['raw']['mse']} for v in VARIANTS}
    improvement = {policy: {'V1_vs_mean_percent': relative_improvement(scores['Mean Baseline'][policy]['mae'], scores['V1'][policy]['mae']),
        'V2_vs_mean_percent': relative_improvement(scores['Mean Baseline'][policy]['mae'], scores['V2'][policy]['mae']),
        'V2_vs_V1_percent': relative_improvement(scores['V1'][policy]['mae'], scores['V2'][policy]['mae'])}
        for policy in selection['reported_output_policies']}
    frame = test.rows[['timestamp', 'hr']].copy()
    frame['workingday'], frame['weathersit'], frame['cnt'] = test.source['workingday'], test.source['weathersit'], test.y
    for name, values in predictions.items():
        frame['prediction_'+name.replace(' ', '_')] = values
    prediction_path = root/'reports/model_test_predictions.csv'
    write_reproducible(prediction_path, frame.to_csv(index=False, float_format='%.17g').encode('utf-8'))
    report = {'schema_version': '1.0', 'phase': 7, 'status': 'PASS', 'campaign_id': receipt['campaign_id'],
        'selected_model_before_test': selected, 'application_policy': selection['application_policy'],
        'primary_comparison_policy': 'raw', 'reported_output_policies': selection['reported_output_policies'],
        'selection_manifest_sha256': sha256(selection_path), 'selection_locked_at_utc': selection['locked_at_utc'],
        'test_load_started_at_utc': test_load_started, 'finished_at_utc': utc_now(),
        'no_refit_after_selection': True, 'selection_changed_after_test': False,
        'test_n': len(test.y), 'comparisons': scores, 'relative_mae_improvements': improvement,
        'sklearn_numerical_comparison_test': comparison, 'selected_model_error_diagnostics_test': diagnostics,
        'test_temporal_window_fixed_before_test': selection['temporal_window_fixed_before_test'],
        'train_validation': training['comparisons'], 'limitations': LIMITATIONS,
        'result_artifact_sha256': {'reports/model_test_predictions.csv': sha256(prediction_path),
            'models/trained/evaluation_receipt.json': sha256(receipt_path)}}
    write_reproducible(report_path, json_bytes(report))
    registry = {'schema_version': '1.0', 'principal_model': selected, 'version': 'phase_6_7_v1',
        'selection_manifest': {'path': 'models/trained/selection_manifest.json', 'sha256': sha256(selection_path)},
        'application_policy': selection['application_policy'], 'display_policy': selection['display_policy'],
        'models': {v: {**selection['models'][v], 'metrics': {'train': training['comparisons'][v]['train'],
            'validation': training['comparisons'][v]['validation'], 'test': scores[v]}} for v in VARIANTS},
        'training_summary': {'path': 'reports/training_summary.json', 'sha256': sha256(root/'reports/training_summary.json')},
        'evaluation_summary': {'path': 'reports/evaluation_summary.json', 'sha256': sha256(report_path)},
        'limitations': LIMITATIONS}
    write_reproducible(root/'models/trained/model_registry.json', json_bytes(registry))
    return report


def make_figures(root):
    """Figures depuis les rapports/prédictions figés ; aucun fit, aucune sélection."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import seaborn as sns

    root = Path(root)
    training = strict_json_load(root/'reports/training_summary.json')
    evaluation = run_evaluation(root)
    frame = pd.read_csv(root/'reports/model_test_predictions.csv')
    selected = evaluation['selected_model_before_test']
    prediction = frame['prediction_'+selected].to_numpy()
    observed = frame['cnt'].to_numpy()
    residual = observed-prediction
    output = root/'reports/figures/model_evaluation'
    output.mkdir(parents=True, exist_ok=True)
    navy, teal, orange = '#142D4E', '#168C91', '#E48535'
    sns.set_theme(style='whitegrid', palette=[navy, teal, orange])
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': navy, 'axes.labelcolor': navy,
        'axes.spines.top': False, 'axes.spines.right': False, 'grid.alpha': .2})
    figures = []

    def finish(fig, filename, title):
        fig.suptitle(title, fontsize=15, color=navy, fontweight='bold')
        fig.tight_layout(rect=(0, 0, 1, .91))
        path = output/filename
        fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        figures.append(path.relative_to(root).as_posix())

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, variant in zip(axes, VARIANTS):
        values = training['variants'][variant]
        trial = values['trials'][values['selected_trial_index']]
        history = np.array(trial['loss_history'])
        reference = training['comparisons']['sklearn_'+variant]['train']['raw']['mse']
        ax.semilogy(np.arange(len(history)), np.maximum(history-reference, 1e-12), color=teal)
        ax.set(xlabel='Mises à jour acceptées', ylabel='MSE − MSE sklearn (plancher 1e−12)',
            title=f'{variant} · {trial["stop_reason"]}')
    finish(fig, '01_convergence.png', 'Convergence sur train — modèles NumPy retenus')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, variant in zip(axes, VARIANTS):
        reference = training['comparisons']['sklearn_'+variant]['train']['raw']['mse']
        for trial, color in zip(training['variants'][variant]['trials'], [navy, orange, teal]):
            history = np.array(trial['loss_history'])
            ax.semilogy(np.arange(len(history)), np.maximum(history-reference, 1e-12), color=color,
                label=f'{trial["factor_over_L"]:g}/L · {trial["iterations"]} it.')
        ax.set(xlabel='Mises à jour acceptées', ylabel='Écart de MSE à sklearn', title=variant)
        ax.legend()
    finish(fig, '02_learning_rates.png', 'Trois taux théoriquement stables — train uniquement')

    model_names = ['Mean Baseline', 'V1', 'V2', 'sklearn_V1', 'sklearn_V2']
    for partition, index in [('validation', '03'), ('test', '04')]:
        fig, axes = plt.subplots(1, 3, figsize=(14, 4.8))
        for ax, metric in zip(axes, ['mae', 'rmse', 'r2']):
            values = [training['comparisons'][name][partition]['raw'][metric] if partition == 'validation'
                else evaluation['comparisons'][name]['raw'][metric] for name in model_names]
            ax.bar(np.arange(5), values, color=[navy, orange, teal, orange, teal], alpha=.85)
            ax.set_xticks(np.arange(5), ['Moyenne', 'V1', 'V2', 'sklearn\nV1', 'sklearn\nV2'], fontsize=9)
            ax.set_title(metric.upper())
            ax.axhline(0, color=navy, linewidth=.7)
            for i, value in enumerate(values):
                ax.annotate(f'{value:.2f}', (i, value), xytext=(0, 5 if value >= 0 else -12),
                    textcoords='offset points', ha='center', fontsize=9)
            ax.margins(y=.15)
        finish(fig, f'{index}_{partition}_metrics.png', f'Comparaison {partition} — prédictions brutes, aucune métrique arrondie en calcul')

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.scatter(observed, prediction, color=teal, alpha=.22, s=13, rasterized=True)
    bounds = [min(0, prediction.min()), max(observed.max(), prediction.max())]
    ax.plot(bounds, bounds, '--', color=orange, label='Prédiction parfaite')
    ax.set(xlabel='Locations observées cnt', ylabel='Prédiction brute')
    ax.legend()
    finish(fig, '05_actual_vs_predicted.png', f'Test · {selected} sélectionné sur validation — observé et prédit')

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.hist(residual, bins=45, color=teal, alpha=.85)
    ax.axvline(0, color=navy, linestyle='--', label='Résidu nul')
    ax.axvline(residual.mean(), color=orange, label=f'Moyenne {residual.mean():.2f}')
    ax.set(xlabel='Résidu = cnt − prédiction brute', ylabel='Effectif')
    ax.legend()
    finish(fig, '06_residual_distribution.png', f'Test · {selected} brut — distribution des {len(residual)} résidus')

    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.scatter(prediction, residual, color=teal, s=13, alpha=.25, rasterized=True)
    ax.axhline(0, color=orange, linestyle='--')
    ax.set(xlabel='Prédiction brute', ylabel='Résidu = cnt − prédiction brute')
    finish(fig, '07_residual_vs_prediction.png', f'Test · {selected} brut — structure des erreurs')

    window = evaluation['test_temporal_window_fixed_before_test']
    mask = frame['timestamp'].str[:10].between(window['start'], window['end'])
    times = pd.to_datetime(frame.loc[mask, 'timestamp'])
    fig, ax = plt.subplots(figsize=(14, 4.8))
    ax.plot(times, observed[mask], color=navy, linewidth=1.2, label='Observé')
    ax.plot(times, prediction[mask], color=teal, linewidth=1.2, label='Prédit brut')
    ax.set(xlabel='Date/heure du dataset (fuseau non documenté)', ylabel='Locations par heure')
    ax.legend()
    fig.autofmt_xdate()
    finish(fig, '08_temporal_window.png', f'Test · {selected} brut — période fixée avant test : {window["start"]} → {window["end"]}')

    groups = evaluation['selected_model_error_diagnostics_test']['hour']
    fig, ax = plt.subplots(figsize=(13, 4.8))
    ax.bar(range(24), [group['metrics']['raw']['mae'] for group in groups], color=teal)
    for group in groups:
        ax.text(group['group'], group['metrics']['raw']['mae']+3, str(group['n']), ha='center', fontsize=8)
    ax.set(xlabel='Heure (nombre au-dessus : effectif)', ylabel='MAE brute', xticks=range(24))
    ax.margins(y=.15)
    finish(fig, '09_hourly_mae.png', f'Test · {selected} brut — erreurs par heure et effectifs')

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for day, ax in zip([0, 1], axes):
        subset = frame[frame['workingday'] == day]
        hourly = subset.groupby('hr')[['cnt', 'prediction_'+selected]].mean()
        counts = subset.groupby('hr').size()
        ax.plot(hourly.index, hourly['cnt'], color=navy, label='Observé moyen')
        ax.plot(hourly.index, hourly['prediction_'+selected], color=teal, label='Prédit brut moyen')
        ax.set(xlabel='Heure', ylabel='Locations moyennes', title=f'workingday={day} · n={len(subset)} · n/heure {counts.min()}–{counts.max()}', xticks=range(0,24,3))
        ax.legend()
    finish(fig, '10_hourly_profiles.png', f'Test · {selected} brut — profils horaires descriptifs')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    for variant, ax in zip(VARIANTS, axes):
        reference = frame['prediction_sklearn_'+variant].to_numpy()
        difference = frame['prediction_'+variant].to_numpy()-reference
        ax.scatter(reference, difference, color=teal, s=10, alpha=.25, rasterized=True)
        ax.axhline(0, color=orange, linestyle='--')
        ax.set(xlabel='Prédiction référence sklearn', ylabel='NumPy − sklearn', title=variant)
    finish(fig, '11_sklearn_comparison.png', 'Test — écart numérique des prédictions, modèles verrouillés')
    return figures
