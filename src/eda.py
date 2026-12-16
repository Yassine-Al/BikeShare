"""EDA descriptive sur train uniquement ; aucun preprocessing ni modèle ajusté."""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.data_inspection import HOUR_COLUMNS, json_safe, markdown_table, sha256_file, verify_sources
from scripts.validate_data_dictionary import strict_json_load

QUANTITATIVE = ['temp', 'atemp', 'hum', 'windspeed', 'cnt']
CATEGORICAL = ['season', 'hr', 'workingday', 'weathersit', 'mnth', 'holiday', 'weekday']
DOMAINS = {'season': list(range(1, 5)), 'hr': list(range(24)), 'workingday': [0, 1],
           'weathersit': list(range(1, 5)), 'mnth': list(range(1, 13)),
           'holiday': [0, 1], 'weekday': list(range(7))}
NAVY, TEAL, ORANGE = '#142D4E', '#168C91', '#E48535'
WEEKDAYS = ['Dim', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam']
SEASONS = ['S1 · hiver*', 'S2 · printemps*', 'S3 · été*', 'S4 · automne*']
FIGURE_NAMES = [
    '01_target_distribution.png', '02_weather_distributions.png',
    '03_category_coverage.png', '04_quantitative_correlations.png',
    '05_weather_target_relations.png', '06_categorical_target.png',
    '07_hourly_profiles.png', '08_calendar_profiles.png',
    '09_training_chronology.png', '10_hour_weekday_heatmap.png',
    '11_seasonal_hourly_profiles.png', '12_temp_atemp_comparison.png',
]


def determine_split(dates: pd.Series, source_sha256: str) -> dict:
    """Choisir les coupures avec dates/effectifs seuls et départage au plus ancien.

    Comparer des écarts entiers évite les égalités numériques approximatives.
    La première coupure laisse au moins deux dates, la seconde au moins une.
    """
    if dates.name != 'dteday' or dates.empty or dates.isna().any():
        raise ValueError('Une série dteday non vide sans valeur manquante est requise')
    strings = dates.astype('string')
    if not strings.str.fullmatch(r'\d{4}-\d{2}-\d{2}').all():
        raise ValueError('Dates attendues au format YYYY-MM-DD')
    pd.to_datetime(strings, format='%Y-%m-%d', errors='raise')
    counts = strings.value_counts().sort_index()
    if len(counts) < 3:
        raise ValueError('Au moins trois dates distinctes sont nécessaires')
    cumulative = counts.cumsum().tolist()
    total = int(counts.sum())
    first = min(range(len(counts) - 2), key=lambda i: (abs(100*cumulative[i] - 70*total), i))
    second = min(range(first + 1, len(counts) - 1),
                 key=lambda i: (abs(100*cumulative[i] - 85*total), i))
    partitions = {}
    for name, start, end in [('train', 0, first), ('validation', first + 1, second),
                              ('test', second + 1, len(counts) - 1)]:
        size = int(counts.iloc[start:end + 1].sum())
        partitions[name] = {'start_date': str(counts.index[start]), 'end_date': str(counts.index[end]),
                             'observations': size, 'distinct_dates': end - start + 1,
                             'fraction': size / total}
    return {
        'schema_version': '1.0', 'source_path': 'data/raw/hour.csv',
        'source_sha256': source_sha256, 'total_observations': total,
        'method': 'chronological_nearest_cumulative_day_boundary',
        'inputs_used': ['dteday', 'observations_per_date'], 'target_or_predictors_used': False,
        'cumulative_targets': [0.70, 0.85], 'tie_break': 'earliest_boundary',
        'nonempty_constraint': 'First boundary leaves two dates; second leaves one date.',
        'partitions': partitions, 'same_date_shared': False, 'shuffle': False,
        'coverage_verified': sum(p['observations'] for p in partitions.values()) == total,
        'protection': {'phase_2_statistical_scope': 'train_only',
            'validation_target_distribution': 'not_analyzed', 'test_target_distribution': 'not_analyzed',
            'validation_role': 'future_experimental_comparisons', 'test_role': 'final_evaluation_only',
            'physical_split_files': 'deferred_to_phase_3'},
    }


def split_from_source(source: Path) -> dict:
    """Lire exclusivement dteday pour déterminer les frontières, jamais cnt."""
    dates = pd.read_csv(source, usecols=['dteday'])['dteday']
    return determine_split(dates, sha256_file(source))


def ensure_split(root: Path) -> dict:
    """Enregistrer la configuration avant EDA ; refuser toute dérive ultérieure."""
    expected = split_from_source(root / 'data/raw/hour.csv')
    path = root / 'config/split_spec.json'
    if path.exists():
        if strict_json_load(path) != expected:
            raise ValueError('La configuration de séparation existante diffère : aucune réécriture automatique')
    else:
        with path.open('x', encoding='utf-8') as target:
            target.write(json.dumps(expected, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    return expected


def assert_training_scope(frame: pd.DataFrame, split: dict) -> None:
    """Arrêter avant tout calcul statistique si une ligne sort de train."""
    bounds = split['partitions']['train']
    if frame.empty or len(frame) != bounds['observations']:
        raise ValueError('Effectif différent de la partition train fixée')
    if list(frame.columns) != HOUR_COLUMNS:
        raise ValueError('Colonnes originales attendues, sans feature transformée')
    if not frame.dteday.between(bounds['start_date'], bounds['end_date']).all():
        raise ValueError('Observation de validation/test détectée dans les calculs EDA')
    if frame.duplicated(['dteday', 'hr']).any():
        raise ValueError('Observation horaire dupliquée')


def load_training_data(source: Path, split: dict) -> pd.DataFrame:
    """Filtrer les enregistrements par date avant conversion de leurs autres champs.

    Les valeurs de cnt et des features hors train ne sont jamais converties en
    tableaux d'analyse. Les champs exclus sont conservés comme source, sans
    statistiques de demande sur casual/registered ni recommandation les utilisant.
    """
    if split_from_source(source) != split:
        raise ValueError('Source ou frontières différentes de la configuration verrouillée')
    bounds = split['partitions']['train']
    with source.open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != HOUR_COLUMNS:
            raise ValueError('En-tête de la source inattendu')
        records = [row for row in reader if bounds['start_date'] <= row['dteday'] <= bounds['end_date']]
    frame = pd.DataFrame(records, columns=HOUR_COLUMNS)
    for column in HOUR_COLUMNS:
        if column != 'dteday':
            frame[column] = pd.to_numeric(frame[column], errors='raise')
    assert_training_scope(frame, split)
    return frame


def grouped_target(frame: pd.DataFrame, keys: list[str]) -> list[dict]:
    """Décrire les groupes observés, sans test causal ni sélection statistique."""
    return frame.groupby(keys, observed=True, sort=True).cnt.agg(
        n='size', mean='mean', median='median', std='std', minimum='min', maximum='max'
    ).reset_index().to_dict(orient='records')


def binned_relationship(frame: pd.DataFrame, variable: str) -> pd.DataFrame:
    """Grille descriptive fixe [0,1] ; aucun encodeur ou prétraitement ajusté."""
    view = frame[[variable, 'cnt']].copy()
    view['interval'] = pd.cut(view[variable], bins=np.linspace(0, 1, 11), include_lowest=True)
    result = view.groupby('interval', observed=False).agg(
        n=('cnt', 'size'), x=(variable, 'mean'), mean=('cnt', 'mean'))
    return result.reset_index(drop=True)


def compute_eda(train: pd.DataFrame, split: dict) -> dict:
    """Calculer tous les résultats scientifiques sur la partition contrôlée seule."""
    assert_training_scope(train, split)
    descriptive = {}
    for name in QUANTITATIVE:
        values = train[name]
        q1, q3 = values.quantile([0.25, 0.75])
        lower, upper = q1 - 1.5*(q3-q1), q3 + 1.5*(q3-q1)
        descriptive[name] = {'count': int(values.count()), 'minimum': values.min(),
            'maximum': values.max(), 'mean': values.mean(), 'median': values.median(),
            'std_ddof_1': values.std(ddof=1), 'q1': q1, 'q3': q3, 'skewness': values.skew(),
            'tukey_lower_fence': lower, 'tukey_upper_fence': upper,
            'outside_tukey_fences': int(((values < lower) | (values > upper)).sum()),
            'outside_source_domain': int(((values < 0) | (values > 1)).sum()) if name != 'cnt' else int((values < 0).sum())}
    frequencies = {name: {str(code): int(train[name].eq(code).sum()) for code in DOMAINS[name]}
                   for name in CATEGORICAL}
    correlations = {method: train[QUANTITATIVE].corr(method=method).to_dict()
                    for method in ['pearson', 'spearman']}
    grouped = {name: grouped_target(train, [name]) for name in CATEGORICAL}
    hourly_work = grouped_target(train, ['workingday', 'hr'])
    hourly_season = grouped_target(train, ['season', 'hr'])
    peaks = {}
    for code in [0, 1]:
        profile = sorted([r for r in hourly_work if r['workingday'] == code], key=lambda r: r['hr'])
        by_hour = {r['hr']: r for r in profile}
        local = [r for r in profile if (r['hr']-1) % 24 in by_hour and (r['hr']+1) % 24 in by_hour
                 and r['mean'] > by_hour[(r['hr']-1) % 24]['mean']
                 and r['mean'] > by_hour[(r['hr']+1) % 24]['mean']]
        peaks[str(code)] = {'largest_mean_hours': sorted(profile, key=lambda r: (-r['mean'], r['hr']))[:3],
                            'local_maxima': sorted(local, key=lambda r: (-r['mean'], r['hr']))}
    daily = train.groupby('dteday', observed=True).agg(
        observed_hours=('hr', 'size'), observed_total=('cnt', 'sum'), mean_per_observed_hour=('cnt', 'mean'))
    counts = train.groupby(['season', 'hr'], observed=True).size()
    seasonal_support = {str(code): {'observations': int(train.season.eq(code).sum()),
        'minimum_per_hour': int(counts.loc[code].reindex(range(24), fill_value=0).min()) if code in counts.index.get_level_values(0) else 0,
        'sufficient_for_profile': bool(code in counts.index.get_level_values(0) and
                counts.loc[code].reindex(range(24), fill_value=0).min() >= 20)} for code in range(1, 5)}
    return json_safe({
        'scope': 'train_only', 'shape': list(train.shape),
        'date_start': train.dteday.min(), 'date_end': train.dteday.max(),
        'dtypes': {name: str(dtype) for name, dtype in train.dtypes.items()},
        'quantitative_variables': QUANTITATIVE, 'excluded_from_statistical_feature_analysis':
            ['instant', 'yr', 'casual', 'registered'],
        'descriptive': descriptive, 'categorical_frequencies': frequencies,
        'correlations': correlations, 'grouped_target': grouped,
        'hourly_workingday': hourly_work, 'hourly_season': hourly_season,
        'peaks_by_workingday': peaks, 'seasonal_support': seasonal_support,
        'daily_chronology': daily.reset_index().to_dict(orient='records'),
        'hour_weekday': grouped_target(train, ['weekday', 'hr']),
        'monthly_calendar_coverage': train.groupby(train.dteday.str[:7]).agg(
            observations=('cnt', 'size'), distinct_dates=('dteday', 'nunique')).reset_index().to_dict(orient='records'),
        'binned_weather': {name: binned_relationship(train, name).to_dict(orient='records') for name in QUANTITATIVE[:-1]},
        'extreme_policy': 'Tukey 1.5 IQR = signal descriptif, pas erreur prouvée ; aucune suppression.',
        'season_labels': 'Interprétation empirique hiver/printemps/été/automne ; codes originaux 1–4 conservés.',
        'uncertainty': 'Pas de causalité, p-values ou IC iid : observations temporellement dépendantes.',
    })


def save_figure(figure, path: Path) -> None:
    """Exporter une image académique à 300 DPI et fermer la figure."""
    import matplotlib.pyplot as plt
    figure.savefig(path, dpi=300, facecolor='white', bbox_inches='tight')
    plt.close(figure)


def make_figures(train: pd.DataFrame, split: dict, output: Path) -> list[str]:
    """Créer douze figures complémentaires ; pas de statistiques sur les holdouts."""
    assert_training_scope(train, split)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import seaborn as sns
    sns.set_theme(style='whitegrid', context='notebook', palette=[TEAL, ORANGE, NAVY])
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.titleweight': 'bold',
        'axes.labelcolor': NAVY, 'text.color': NAVY, 'axes.spines.top': False,
        'axes.spines.right': False, 'grid.alpha': .2, 'font.size': 10})
    output.mkdir(parents=True, exist_ok=True)
    subtitle = f"Train uniquement · {train.dteday.min()} → {train.dteday.max()} · n={len(train):,}"

    def finish(fig, index, title, note=''):
        fig.suptitle(title + '\n' + subtitle, fontsize=15, fontweight='bold', y=.99)
        if note:
            fig.text(.01, .01, note, fontsize=9, color=NAVY)
        fig.tight_layout(rect=(0, .055 if note else .01, 1, .90))
        save_figure(fig, output / FIGURE_NAMES[index])

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    sns.histplot(train, x='cnt', bins=45, color=TEAL, ax=axes[0])
    axes[0].set(xlabel='Locations réalisées / heure', ylabel='Nombre d’observations', title='Distribution de cnt')
    sns.boxplot(train, x='cnt', color=ORANGE, ax=axes[1], fliersize=2)
    axes[1].set(xlabel='Locations réalisées / heure', title='Dispersion et valeurs extrêmes statistiques')
    finish(fig, 0, 'La cible horaire et sa dispersion', 'Moustaches à 1,5 IQR ; les points extrêmes ne sont pas supprimés.')

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, name in zip(axes.flat, QUANTITATIVE[:-1]):
        sns.histplot(train, x=name, bins=30, color=TEAL, ax=ax)
        ax.set(xlabel=f'{name} (échelle normalisée source)', ylabel='Observations', title=name)
    finish(fig, 1, 'Distributions des conditions météorologiques', 'Pas de conversion Celsius ni d’unité physique du vent confirmée.')

    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    for ax, name in zip(axes.flat, ['weathersit', 'hr', 'season', 'workingday']):
        counts = train[name].value_counts().reindex(DOMAINS[name], fill_value=0)
        bars = ax.bar(range(len(counts)), counts.values, color=TEAL)
        ax.set(xticks=range(len(counts)), xticklabels=SEASONS if name == 'season' else counts.index,
               xlabel=name, ylabel='Observations', title=f'Couverture de {name}')
        ax.bar_label(bars, fontsize=7 if name == 'hr' else 9, rotation=90 if name == 'hr' else 0, padding=3)
        ax.margins(y=.20)
    finish(fig, 2, 'Effectifs et catégories sous-représentées', '* Libellés saisonniers empiriques ; 0 = non ouvrable, 1 = ouvrable.')

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    for ax, method in zip(axes, ['pearson', 'spearman']):
        sns.heatmap(train[QUANTITATIVE].corr(method=method), annot=True, fmt='.2f',
                    cmap='BrBG', vmin=-1, vmax=1, center=0, square=True, ax=ax,
                    cbar_kws={'label': 'Corrélation'})
        ax.set_title(method.capitalize())
    finish(fig, 3, 'Relations quantitatives : Pearson et Spearman', 'Codes catégoriels et composantes de cnt exclus ; corrélation ≠ causalité.')

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    for ax, name in zip(axes.flat, QUANTITATIVE[:-1]):
        ax.scatter(train[name], train.cnt, s=7, alpha=.10, color=TEAL, rasterized=True)
        binned = binned_relationship(train, name)
        ax.plot(binned.x, binned['mean'], color=ORANGE, marker='o', linewidth=2,
                label='Moyenne par intervalle fixe de 0,1')
        ax.set(xlabel=f'{name} (normalisée)', ylabel='Locations / heure', title=f'{name} et cnt')
        ax.legend(fontsize=8)
    finish(fig, 4, 'Météo et locations : dispersion et profils descriptifs', 'Moyennes par classes pour visualisation uniquement ; facteurs temporels non contrôlés.')

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    for ax, name in zip(axes.flat, ['weathersit', 'season', 'workingday', 'holiday', 'weekday', 'mnth']):
        order = DOMAINS[name]
        sns.boxplot(train, x=name, y='cnt', order=order, color='#A5D8D6', fliersize=1, ax=ax)
        counts = train[name].value_counts()
        names = SEASONS if name == 'season' else WEEKDAYS if name == 'weekday' else [str(x) for x in order]
        ax.set_xticks(range(len(order)), [f'{label}\nn={int(counts.get(code, 0))}' for code, label in zip(order, names)])
        ax.tick_params(axis='x', labelsize=8)
        if name == 'mnth':
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right', fontsize=7)
        ax.set(xlabel=name, ylabel='Locations / heure', title=f'Dispersion selon {name}')
    finish(fig, 5, 'Comparaisons catégorielles et effectifs', '* Saisons : interprétation empirique. Petits groupes : conclusions fragiles, aucune suppression.')

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    profile = train.groupby('hr').cnt.agg(['mean', 'median'])
    axes[0].plot(profile.index, profile['mean'], color=TEAL, marker='o', label='Moyenne')
    axes[0].plot(profile.index, profile['median'], color=ORANGE, marker='s', label='Médiane')
    for code, color in [(0, ORANGE), (1, TEAL)]:
        group = train.loc[train.workingday.eq(code)]
        profile = group.groupby('hr').cnt.mean()
        axes[1].plot(profile.index, profile, color=color, marker='o',
                     label=f'{"Non ouvrable" if code == 0 else "Ouvrable"} · n={len(group)}')
    for ax in axes:
        ax.set(xlabel='Heure (code 0–23)', ylabel='Locations / heure', xticks=range(0, 24, 2))
        ax.legend(fontsize=9)
    axes[0].set_title('Profil global : moyenne et médiane')
    axes[1].set_title('Profils selon workingday')
    finish(fig, 6, 'Structure horaire et caractère ouvrable', 'Moyennes des seules observations présentes ; aucune heure absente remplacée par zéro.')

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    for ax, name in zip(axes, ['weekday', 'mnth']):
        stats = train.groupby(name).cnt.agg(['mean', 'size']).reindex(DOMAINS[name])
        bars = ax.bar(range(len(stats)), stats['mean'], color=TEAL)
        labels = WEEKDAYS if name == 'weekday' else [str(x) for x in DOMAINS[name]]
        ax.set(xticks=range(len(stats)), xticklabels=labels, xlabel=name,
               ylabel='Locations moyennes / heure', title=f'Moyenne selon {name}')
        ax.bar_label(bars, labels=[f'n={int(n)}' for n in stats['size']], fontsize=8, rotation=45, padding=4)
        ax.margins(y=.3)
    finish(fig, 7, 'Profils calendaires et couverture inégale', 'Mois regroupés sur la période train : années, saisons et conditions ne sont pas équilibrées.')

    daily = train.groupby('dteday').agg(total=('cnt', 'sum'), hourly=('cnt', 'mean'), n=('cnt', 'size'))
    dates = pd.to_datetime(daily.index)
    fig, axes = plt.subplots(3, 1, figsize=(13, 9), sharex=True)
    for ax, key, color, label in zip(axes, ['total', 'hourly', 'n'], [NAVY, TEAL, ORANGE],
                                    ['Locations / jour\n(somme observée)', 'Locations / heure\n(moyenne observée)', 'Heures observées\npar jour']):
        ax.plot(dates, daily[key], color=color, linewidth=.8)
        ax.set_ylabel(label)
    axes[-1].set(xlabel='Date civile naïve — train uniquement', ylim=(0, 25))
    finish(fig, 8, 'Chronologie d’entraînement et couverture quotidienne', 'Sommes observées : les journées incomplètes sont conservées, sans imputation.')

    means = train.pivot_table(index='hr', columns='weekday', values='cnt', aggfunc='mean').reindex(index=range(24), columns=range(7))
    counts = train.pivot_table(index='hr', columns='weekday', values='cnt', aggfunc='size').reindex(index=range(24), columns=range(7))
    fig, axes = plt.subplots(1, 2, figsize=(12, 9))
    for ax, matrix, title, fmt in [(axes[0], means, 'Moyenne des locations / heure', '.0f'),
                                    (axes[1], counts, 'Nombre d’observations', '.0f')]:
        sns.heatmap(matrix, cmap='YlGnBu', annot=True, fmt=fmt, ax=ax, xticklabels=WEEKDAYS,
                    annot_kws={'fontsize': 7}, cbar_kws={'label': title})
        ax.set(xlabel='Jour (dimanche = 0)', ylabel='Heure', title=title)
    finish(fig, 9, 'Heure × jour de la semaine : niveau et support')

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    for code, color in zip(range(1, 5), [NAVY, TEAL, ORANGE, '#826A9E']):
        group = train.loc[train.season.eq(code)].groupby('hr').cnt.agg(['mean', 'size']).reindex(range(24))
        if group['size'].fillna(0).min() >= 20:
            axes[0].plot(group.index, group['mean'], color=color,
                         label=f'{SEASONS[code-1]} · n={int(group["size"].sum())}')
    axes[0].set(xlabel='Heure', ylabel='Locations moyennes / heure', xticks=range(0, 24, 3), title='Profils suffisamment représentés')
    axes[0].legend(fontsize=8)
    support = pd.crosstab(train.season, train.hr).reindex(index=range(1, 5), columns=range(24), fill_value=0)
    sns.heatmap(support, cmap='YlGnBu', yticklabels=SEASONS, ax=axes[1], cbar_kws={'label': 'Observations'})
    axes[1].tick_params(axis='y', labelrotation=0, labelsize=9)
    axes[1].set(xlabel='Heure', ylabel='Code saisonnier', title='Support de chaque profil')
    finish(fig, 10, 'Profils horaires selon les saisons', '* Libellés empiriques. Seuil descriptif : ≥20 observations à chaque heure ; aucun modèle ajusté.')

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    axes[0].scatter(train.temp, train.atemp, s=7, alpha=.12, color=TEAL)
    axes[0].set(xlabel='temp normalisée', ylabel='atemp normalisée', title='Redondance potentielle entre températures')
    for name, color in [('temp', TEAL), ('atemp', ORANGE)]:
        bins = binned_relationship(train, name)
        axes[1].plot(bins.x, bins['mean'], marker='o', color=color, label=name)
    axes[1].set(xlabel='Échelle normalisée propre à chaque variable', ylabel='Locations moyennes / heure', title='Profils selon chaque indicateur')
    axes[1].legend()
    finish(fig, 11, 'Comparer temp et atemp sans conversion physique arbitraire', 'Les échelles normalisées ne représentent pas un même nombre de degrés Celsius.')
    return ['reports/figures/eda/' + name for name in FIGURE_NAMES]


def render_report(summary: dict) -> str:
    """Rédiger une synthèse française fondée exclusivement sur les calculs train."""
    analysis = summary['analysis']
    descriptive = analysis['descriptive']
    stats = markdown_table(['Variable', 'n', 'Min', 'Q1', 'Médiane', 'Moyenne', 'Q3', 'Écart-type', 'Max', 'Asymétrie'],
        [[name, d['count'], *[f'{d[k]:.4f}' if d[k] is not None else 'non défini' for k in
          ['minimum', 'q1', 'median', 'mean', 'q3', 'std_ddof_1', 'maximum', 'skewness']]] for name, d in descriptive.items()])
    parts = markdown_table(['Partition', 'Début', 'Fin', 'n', 'Proportion'],
        [[name, d['start_date'], d['end_date'], d['observations'], f'{d["fraction"]:.4%}']
         for name, d in summary['split']['partitions'].items()])
    correlation_rows = [[name, f'{analysis["correlations"]["pearson"][name]["cnt"]:.4f}',
                          f'{analysis["correlations"]["spearman"][name]["cnt"]:.4f}'] for name in QUANTITATIVE[:-1]]
    correlations = markdown_table(['Variable', 'Pearson avec cnt', 'Spearman avec cnt'], correlation_rows)
    peaks = []
    for code, label in [('0', 'non ouvrables'), ('1', 'ouvrables')]:
        rows = analysis['peaks_by_workingday'][code]['largest_mean_hours']
        peaks.append(f'- Jours {label} : ' + '; '.join(f'{r["hr"]} h : {r["mean"]:.1f} locations/h (n={r["n"]})' for r in rows) + '.')
    groups = markdown_table(['Variable', 'Code', 'n', 'Moyenne cnt', 'Médiane cnt'],
        [[name, row[name], row['n'], f'{row["mean"]:.2f}', f'{row["median"]:.2f}']
         for name in ['weathersit', 'season', 'workingday', 'holiday', 'weekday', 'mnth']
         for row in analysis['grouped_target'][name]])
    cnt = descriptive['cnt']
    rtemp = analysis['correlations']['pearson']['temp']['atemp']
    rare = analysis['categorical_frequencies']['weathersit']
    images = '\n'.join(f'### {Path(path).stem}\n\n![{Path(path).stem}](figures/eda/{Path(path).name})\n' for path in summary['figures'])
    return f'''# Analyse exploratoire — phase 2

## Périmètre et protection temporelle

Exécution UTC : {summary['generated_at_utc']}. Données UCI Bike Sharing 275,
Washington D.C. 2011–2012, licence CC BY 4.0 ; attribution dans docs/dataset.md.
Toutes les statistiques et figures ci-dessous portent sur **train uniquement**.
Les dates/effectifs quotidiens seuls fixent les frontières, avant les calculs sur
cnt ou les features. Coupures les plus proches des cumuls 70 % et 85 %, égalités
départagées vers la date la plus ancienne, trois ensembles non vides.

{parts}

Configuration : config/split_spec.json, liée au SHA-256 de hour.csv. Les dates
ne se chevauchent pas et les 17 379 lignes sont couvertes une fois. Les cibles de
validation/test ne sont ni décrites ni utilisées ; leurs tailles et dates servent
uniquement à contrôler la séparation. Aucun dataset découpé exporté.

## Statistiques descriptives de train

{analysis['shape'][0]} observations, {analysis['shape'][1]} colonnes sources ; types détaillés dans le JSON.
instant/yr/casual/registered sont exclus des analyses de pertinence statistique.
Les codes catégoriels ne sont pas traités comme des variables continues.
Les quatre variables météo conservent leur échelle normalisée d'origine.

{stats}

Écart-type échantillonnal (ddof=1), quartiles pandas par interpolation linéaire,
asymétrie empirique corrigée. Pour cnt : {cnt['outside_tukey_fences']} observations
hors bornes de Tukey [{cnt['tukey_lower_fence']:.2f}, {cnt['tukey_upper_fence']:.2f}].
Ces valeurs sont des extrêmes statistiques, pas des erreurs démontrées. Aucune
ligne supprimée, valeur transformée ou imputation produite.
L'asymétrie de cnt vaut {cnt['skewness']:.3f} : la queue droite et la moyenne
supérieure à la médiane justifient de présenter les deux mesures. Pour windspeed,
{descriptive['windspeed']['outside_tukey_fences']} valeurs dépassent les bornes
de Tukey, tout en restant dans le domaine source autorisé.

## Relations quantitatives et redondances

{correlations}

Les températures présentent une association marginale positive avec cnt,
l'humidité une association négative. Le vent a une corrélation marginale faible
et positive dans cet échantillon : ne pas en déduire qu'il favorise causalement
les locations ou qu'il est inutile au modèle.

temp/atemp : Pearson **{rtemp:.4f}** sur train. Leur redondance potentielle justifie
une comparaison progressive temp seule / atemp seule en validation, sans ajouter
automatiquement les deux. Les profils par classes des figures sont descriptifs,
pas des features calculées ni des courbes de régression ajustées. Une corrélation
marginale faible ne suffit pas à éliminer une variable : heure, saison et autres
facteurs peuvent modifier ou confondre les relations. Aucune conclusion causale.
La dispersion et les différences entre moyennes par classes invitent à étudier
des effets non affines, sans prouver leur forme fonctionnelle ou leur utilité prédictive.

## Groupes catégoriels et effectifs

{groups}

weathersit : effectifs train {rare}. Les catégories absentes ou très rares
ne permettent pas une conclusion robuste ; aucune fusion ou suppression.
Saisons : codes 1–4 inchangés ; hiver/printemps/été/automne sont des interprétations
empiriques, le Readme restant contradictoire. Les tableaux détaillent le support.
Les mois, saisons et années ne sont pas représentés en durées égales : éviter
d'attribuer leurs différences uniquement au calendrier. Les fériés sont ceux du
contexte historique DC, sans calendrier local de remplacement.

## Structure temporelle et pointes observées

Heures dont les moyennes sont les plus élevées sur train :

{chr(10).join(peaks)}

Les maxima locaux et effectifs de chaque heure sont disponibles dans le JSON.
Comparer les profils et leurs changements de pente : une seule pente affine de hr
ne peut représenter librement ces variations. La médiane complète la moyenne
pour une cible dispersée. Les sommes journalières ne concernent que les heures
présentes ; la figure chronologique affiche aussi le nombre d'heures par date.
Une heure absente ne vaut pas zéro location. Timestamps naïfs, sans correction DST.
Les profils saisonniers ne sont affichés que si chaque heure a ≥20 observations,
seuil descriptif annoncé, sans extrapolation vers un groupe absent.

## Recommandations à tester dans les phases autorisées

- **V1** : conserver les sept sources prévues, hr numérique comme référence simple,
  workingday binaire, season/weathersit catégoriels avec référence cohérente et
  intercept. La forme horaire motive une baseline critique, sans bénéfice promis.
- **V2** : comparer One-Hot de hr et encodage cyclique ; une première harmonique
  seule ne garantit pas de capturer plusieurs pointes. Étudier hr×workingday,
  ajouts progressifs des candidates et redondances calendaires/thermiques.
- **Phase 3** : produire les fichiers séparés selon les frontières fixées ; apprendre
  tout encodeur, standardisation ou règle statistique exclusivement sur train.
  Une standardisation peut faciliter la descente de gradient, sans statistique
  de preprocessing ajustée ici. Conserver le même traitement en prédiction.
- Support catégoriel appris à contrôler sur train ; catégories non apprises refusées
  selon le contrat existant. Préserver les extrêmes valides tant qu'aucune autre
  politique n'est justifiée. Aucune conversion Celsius/vent arbitraire.
- Sélection définitive, encodages et interactions seront comparés sur validation,
  jamais sur test. casual/registered restent interdits ; yr reste exclue par conception.
  V1/V2 gardent NumPy from scratch et descente de gradient, aucun autre modèle principal.

## Limites et reproductibilité

EDA observationnelle : dépendance temporelle, facteurs confondants, couverture
inégale et rareté des événements. Aucun test de significativité ou intervalle iid
injustifié, aucune performance de modèle. Une courbe de moyenne n'est pas une
preuve de causalité ou de gain en prédiction. La généralisation hors période/ville
n'est pas démontrée ; météo observée et prévision opérationnelle restent distinctes.
L'analyse n'évalue pas la distribution de validation/test ni leur performance.
Les résultats numériques complets et fréquences sont dans reports/eda_summary.json.

```powershell
.\\.venv\\Scripts\\python.exe scripts/run_eda.py
.\\.venv\\Scripts\\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand notebooks/01_eda.ipynb
.\\.venv\\Scripts\\python.exe -m pytest tests -v
.\\.venv\\Scripts\\python.exe -m pip check
```

Le notebook réutilise src/eda.py et compare ses résultats au rapport JSON. Les
figures PNG sont exportées à 300 DPI ; aucun échantillonnage aléatoire des données.
Le script refuse une dérive des frontières et vérifie les cinq sources avant/après.
Le validateur global de phase 1 décrit un état historique sans EDA : ses contrôles
de périmètre sur src/notebooks/figures ne constituent plus un contrôle de phase 2.
Son code et les 162 anciens tests restent conservés, sans masquer un échec.

## Figures (train uniquement)

{images}
'''


def run_eda(root: Path) -> dict:
    """Orchestrer 2.0–2.5 avec une configuration fixée avant les statistiques."""
    root = Path(root)
    before = verify_sources(root)
    previous_phase = strict_json_load(root / 'reports/phase_1_validation.json')
    for name, item in before.items():
        if item['sha256'] != previous_phase['source_inventory'][name]['sha256']:
            raise ValueError(f'Empreinte différente de la phase 1 : {name}')
    split = ensure_split(root)  # Persisté avant de charger les colonnes statistiques.
    train = load_training_data(root / 'data/raw/hour.csv', split)
    analysis = compute_eda(train, split)
    figures = make_figures(train, split, root / 'reports/figures/eda')
    summary = {'phase': 2, 'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'split': split, 'analysis': analysis, 'figures': figures,
        'source_integrity': {'before': before, 'after': verify_sources(root)},
        'scope': {'statistical_partition': 'train', 'holdout_target_analysis': False,
                  'fitted_preprocessing': False, 'model_trained': False,
                  'physical_split_exported': False, 'feature_spec_modified': False}}
    if summary['source_integrity']['before'] != summary['source_integrity']['after']:
        raise ValueError('Les sources ont changé pendant l’EDA')
    (root / 'reports/eda_summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    (root / 'reports/eda_report.md').write_text(render_report(summary), encoding='utf-8')
    return summary
