"""Préparation V1/V2 transparente : aucun modèle prédictif, fit sur X_train seul."""
from __future__ import annotations

import copy
import io
import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

from scripts.validate_data_dictionary import strict_json_load
from src.data_inspection import HOUR_COLUMNS, sha256_file, verify_sources

SOURCE_FEATURES = ['season', 'hr', 'workingday', 'weathersit', 'temp', 'hum', 'windspeed']
CATEGORICAL = ['season', 'hr', 'workingday', 'weathersit']
DOMAINS = {'season': list(range(1, 5)), 'hr': list(range(24)),
           'workingday': [0, 1], 'weathersit': list(range(1, 5))}
FORBIDDEN_FEATURES = {'casual', 'registered', 'cnt', 'instant', 'yr', 'dteday'}
PREPROCESSING_VERSION = '1.0'
RARE_THRESHOLD = 20


class PreprocessingWarning(UserWarning):
    """Support catégoriel faible ou extrapolation dans un domaine pourtant valide."""


def write_reproducible(path: Path, content: bytes) -> None:
    """Créer un artefact ou confirmer son identité ; refuser une dérive silencieuse."""
    path = Path(path)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f'Artefact existant différent : {path.name}')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as target:
        target.write(content)


def json_bytes(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')


class BikeSharePreprocessor:
    """Valider sept champs nommés, apprendre un état et produire X float64.

    Les colonnes peuvent être fournies dans tout ordre : le mapping par nom est
    canonique. L'ordre des lignes est conservé, sans tri ni index ajouté à X.
    L'appelant doit passer exclusivement X_train à fit ; le script le garantit
    avec les frontières enregistrées. transform ne modifie jamais les paramètres.
    """

    def __init__(self, variant: str = 'V1'):
        if variant not in ('V1', 'V2'):
            raise ValueError('Variante attendue : V1 ou V2')
        self.variant = variant
        self._state = None

    @property
    def numeric_columns(self) -> list[str]:
        return (['hr'] if self.variant == 'V1' else []) + ['temp', 'hum', 'windspeed']

    @staticmethod
    def _validate_inputs(frame: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(frame, pd.DataFrame) or frame.empty:
            raise ValueError('Un DataFrame non vide est requis, y compris pour une seule observation')
        if not frame.columns.is_unique or set(frame.columns) != set(SOURCE_FEATURES):
            raise ValueError('Exactement les sept colonnes sources sont requises ; champs supplémentaires/interdits refusés')
        selected = frame.loc[:, SOURCE_FEATURES]
        for name in SOURCE_FEATURES:
            values = selected[name]
            if values.isna().any():
                raise ValueError(f'{name} : entrée manquante interdite')
            if (pd.api.types.is_bool_dtype(values.dtype)
                    or not pd.api.types.is_numeric_dtype(values.dtype)
                    or pd.api.types.is_complex_dtype(values.dtype)):
                raise ValueError(f'{name} : type numérique réel requis, sans chaîne ni booléen')
            if name in CATEGORICAL and not pd.api.types.is_integer_dtype(values.dtype):
                raise ValueError(f'{name} : type entier requis, aucune conversion implicite')
            numeric = values.to_numpy(dtype=np.float64)
            if not np.isfinite(numeric).all():
                raise ValueError(f'{name} : NaN ou Infinity interdit')
            if name in CATEGORICAL:
                if not values.isin(DOMAINS[name]).all():
                    raise ValueError(f'{name} : catégorie inconnue/hors domaine autorisé')
            elif not values.between(0, 1).all():
                raise ValueError(f'{name} : valeur hors domaine normalisé [0,1]')
        return selected

    def _require_fit(self) -> None:
        if self._state is None:
            raise ValueError('Appeler fit(X_train) avant transform, save ou get_feature_names')

    def _derived_names(self) -> list[str]:
        def indicators(name):
            return [f'{name}_{code}' for code in self._state['categories'][name]['values'][1:]]
        names = indicators('season')
        names += ['hr'] if self.variant == 'V1' else indicators('hr')
        names += ['workingday', *indicators('weathersit'), 'temp', 'hum', 'windspeed']
        if self.variant == 'V2':
            names += [f'{name}_x_workingday' for name in indicators('hr')]
        return names

    def fit(self, X_train: pd.DataFrame):
        frame = self._validate_inputs(X_train)
        categories = {}
        for name in CATEGORICAL:
            counts = frame[name].value_counts().sort_index()
            values = [int(code) for code in counts.index]
            categories[name] = {'values': values, 'reference': values[0],
                                'counts': {str(code): int(counts.loc[code]) for code in values}}
        numeric = {}
        for name in self.numeric_columns:
            values = frame[name].to_numpy(dtype=np.float64)
            constant = bool(np.all(values == values[0]))
            std = 0.0 if constant else float(values.std(ddof=0))
            numeric[name] = {'mean': float(values[0]) if constant else float(values.mean()), 'std_ddof_0': std,
                'scale': std if std > 0 else 1.0, 'constant': std == 0,
                'minimum': float(values.min()), 'maximum': float(values.max())}
        self._state = {'schema_version': PREPROCESSING_VERSION, 'variant': self.variant,
            'source_features': list(SOURCE_FEATURES), 'fitted_samples': len(frame),
            'categories': categories, 'numeric': numeric, 'rare_threshold': RARE_THRESHOLD,
            'constant_policy': 'center_and_use_unit_scale', 'dtype': 'float64', 'intercept_in_X': False}
        self._state['feature_names'] = self._derived_names()
        rare = [f'{name}={code} (n={count})' for name, details in categories.items()
                for code, count in details['counts'].items() if count < RARE_THRESHOLD]
        if rare:
            warnings.warn('Catégories rares apprises sur train : ' + ', '.join(rare), PreprocessingWarning, stacklevel=2)
        return self

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        self._require_fit()
        frame = self._validate_inputs(X)
        alerts = []
        for name in CATEGORICAL:
            learned = self._state['categories'][name]
            unknown = sorted(set(int(code) for code in frame[name].unique()) - set(learned['values']))
            if unknown:
                message = f'{name} : catégories valides mais absentes de train : {unknown} ; transformation refusée'
                warnings.warn(message, PreprocessingWarning, stacklevel=2)
                raise ValueError(message)
            rare = [code for code in frame[name].unique()
                    if learned['counts'][str(int(code))] < self._state['rare_threshold']]
            if rare:
                alerts.append(f'{name} : support rare ' + ', '.join(
                    f'{int(code)} (n_train={learned["counts"][str(int(code))]})' for code in sorted(rare)))
        for name, parameters in self._state['numeric'].items():
            if name == 'hr':
                continue  # Le support catégoriel prévaut sur une extrapolation numérique de hr.
            outside = ~frame[name].between(parameters['minimum'], parameters['maximum'])
            if outside.any():
                alerts.append(f'{name} : {int(outside.sum())} valeurs dans [0,1] mais hors intervalle train '
                              f'[{parameters["minimum"]}, {parameters["maximum"]}]')
        if alerts:
            warnings.warn('; '.join(alerts), PreprocessingWarning, stacklevel=2)

        def one_hot(name):
            return [frame[name].eq(code).to_numpy(dtype=np.float64)
                    for code in self._state['categories'][name]['values'][1:]]

        def standardized(name):
            parameters = self._state['numeric'][name]
            return (frame[name].to_numpy(dtype=np.float64) - parameters['mean']) / parameters['scale']

        hourly = one_hot('hr') if self.variant == 'V2' else []
        working = frame.workingday.to_numpy(dtype=np.float64)
        columns = one_hot('season') + ([standardized('hr')] if self.variant == 'V1' else hourly)
        columns += [working, *one_hot('weathersit'), *[standardized(name) for name in ['temp', 'hum', 'windspeed']]]
        if self.variant == 'V2':
            columns += [indicator * working for indicator in hourly]
        matrix = np.column_stack(columns).astype(np.float64, copy=False)
        if matrix.shape != (len(frame), len(self.get_feature_names())) or not np.isfinite(matrix).all():
            raise ValueError('Matrice transformée incohérente ou non finie')
        return matrix

    def fit_transform(self, X_train: pd.DataFrame) -> np.ndarray:
        return self.fit(X_train).transform(X_train)

    def get_feature_names(self) -> list[str]:
        self._require_fit()
        return list(self._state['feature_names'])

    def to_dict(self) -> dict:
        self._require_fit()
        return copy.deepcopy(self._state)

    def save(self, path: Path) -> None:
        write_reproducible(Path(path), json_bytes(self.to_dict()))

    @classmethod
    def load(cls, path: Path):
        """Recharger un JSON strict, sans pickle ni exécution de code sérialisé."""
        state = strict_json_load(Path(path))
        if (state.get('schema_version') != PREPROCESSING_VERSION
                or state.get('source_features') != SOURCE_FEATURES
                or state.get('dtype') != 'float64' or state.get('intercept_in_X') is not False
                or type(state.get('fitted_samples')) is not int or state['fitted_samples'] <= 0
                or state.get('rare_threshold') != RARE_THRESHOLD
                or state.get('constant_policy') != 'center_and_use_unit_scale'):
            raise ValueError('État de preprocessing incompatible')
        processor = cls(state.get('variant'))
        if set(state.get('categories', {})) != set(CATEGORICAL):
            raise ValueError('Catégories sérialisées incomplètes')
        for name in CATEGORICAL:
            details = state['categories'][name]
            values = details['values']
            if (not values or any(type(code) is not int or code not in DOMAINS[name] for code in values)
                    or values != sorted(set(values)) or details['reference'] != values[0]
                    or set(details['counts']) != {str(code) for code in values}
                    or any(type(n) is not int or n <= 0 for n in details['counts'].values())
                    or sum(details['counts'].values()) != state['fitted_samples']):
                raise ValueError(f'Support catégoriel sérialisé invalide : {name}')
        if set(state.get('numeric', {})) != set(processor.numeric_columns):
            raise ValueError('Paramètres numériques incomplets')
        for name, parameters in state['numeric'].items():
            values = [parameters[k] for k in ['mean', 'std_ddof_0', 'scale', 'minimum', 'maximum']]
            if (any(type(value) not in (int, float) for value in values)
                    or not np.isfinite(values).all() or parameters['std_ddof_0'] < 0
                    or parameters['scale'] != (parameters['std_ddof_0'] or 1.0)
                    or parameters['constant'] is not (parameters['std_ddof_0'] == 0)
                    or not parameters['minimum'] <= parameters['mean'] <= parameters['maximum']):
                raise ValueError(f'Standardisation sérialisée invalide : {name}')
        processor._state = state
        if state['feature_names'] != processor._derived_names():
            raise ValueError('Ordre des features sérialisées incohérent')
        return processor


def partition_source(frame: pd.DataFrame, split: dict) -> dict[str, pd.DataFrame]:
    """Appliquer les frontières existantes ; ne jamais les recalculer ou trier les lignes."""
    if list(frame.columns) != HOUR_COLUMNS or frame.empty:
        raise ValueError('Source horaire complète attendue')
    timestamp = pd.to_datetime(frame.dteday, format='%Y-%m-%d') + pd.to_timedelta(frame.hr, unit='h')
    if not timestamp.is_monotonic_increasing or timestamp.duplicated().any() or not frame.instant.is_unique:
        raise ValueError('Ordre chronologique ou identifiants non uniques')
    if not frame.index.is_unique:
        raise ValueError('Index source dupliqué')
    partitions = {}
    seen = set()
    previous_end = None
    for name in ['train', 'validation', 'test']:
        boundaries = split['partitions'][name]
        start, end = boundaries['start_date'], boundaries['end_date']
        if start > end or (previous_end is not None and start <= previous_end):
            raise ValueError('Frontières temporelles chevauchantes ou inversées')
        subset = frame.loc[frame.dteday.between(start, end)].copy()
        if len(subset) != boundaries['observations'] or subset.empty:
            raise ValueError(f'Effectif incorrect pour {name}')
        if seen.intersection(subset.index):
            raise ValueError('Chevauchement des observations')
        seen.update(subset.index)
        partitions[name] = subset
        previous_end = end
    if seen != set(frame.index) or len(frame) != split['total_observations']:
        raise ValueError('Observation perdue ou effectif total incohérent')
    return partitions


def save_array(path: Path, values: np.ndarray) -> None:
    buffer = io.BytesIO()
    np.save(buffer, values, allow_pickle=False)
    write_reproducible(path, buffer.getvalue())


def prepare_data(root: Path) -> dict:
    """Séparer physiquement, ajuster sur train et exporter les deux représentations."""
    root = Path(root)
    before = verify_sources(root)
    previous = strict_json_load(root / 'reports/phase_1_validation.json')['source_inventory']
    if before != previous:
        raise ValueError('Sources différentes de la phase 1')
    split_path = root / 'config/split_spec.json'
    split_hash = sha256_file(split_path)
    split = strict_json_load(split_path)
    eda_split = strict_json_load(root / 'reports/eda_summary.json')['split']
    if split != eda_split or split['source_sha256'] != before['hour.csv']['sha256']:
        raise ValueError('Frontières différentes de la configuration validée en phase 2')
    frame = pd.read_csv(root / 'data/raw/hour.csv')
    partitions = partition_source(frame, split)
    processed = root / 'data/processed'
    manifest = {'schema_version': PREPROCESSING_VERSION, 'sources': before,
        'split_spec_sha256': split_hash, 'feature_spec_sha256': sha256_file(root / 'config/feature_spec.json'),
        'target': {'name': 'cnt', 'unit': 'locations_per_hour', 'dtype': 'int64', 'transformed': False},
        'row_order': 'original_source_order', 'partitions': {}, 'representations': {},
        'extension_points': {'status': 'planned_not_implemented', 'candidates': ['mnth', 'holiday', 'weekday'],
            'alternative_temperature': 'atemp_instead_of_temp', 'alternative_hour_encoding': 'cyclic_instead_of_one_hot',
            'policy': 'Versionner le contrat et le preprocessing avant activation ; comparer sur validation uniquement.'}}
    train = partitions['train'].loc[:, SOURCE_FEATURES]
    alerts = []
    matrices = {}
    for variant in ['V1', 'V2']:
        processor = BikeSharePreprocessor(variant)
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always', PreprocessingWarning)
            processor.fit(train)
            artifact = root / f'models/preprocessors/{variant.lower()}.json'
            processor.save(artifact)
            reloaded = BikeSharePreprocessor.load(artifact)
            independent = BikeSharePreprocessor(variant).fit(train)
            if independent.to_dict() != processor.to_dict():
                raise ValueError('Fit non déterministe')
            fitted_state = processor.to_dict()
            for name, subset in partitions.items():
                X = processor.transform(subset.loc[:, SOURCE_FEATURES])
                if (not np.array_equal(X, reloaded.transform(subset.loc[:, SOURCE_FEATURES]))
                        or not np.array_equal(X, independent.transform(subset.loc[:, SOURCE_FEATURES]))):
                    raise ValueError('Transformation non reproductible ou sérialisation différente')
                path = processed / f'{variant}/{name}.npy'
                save_array(path, X)
                if not np.array_equal(np.load(path, allow_pickle=False), X):
                    raise ValueError('Matrice sauvegardée différente')
                matrices[(variant, name)] = X
            if processor.to_dict() != fitted_state:
                raise ValueError('Paramètres modifiés pendant transform')
            alerts.extend({'variant': variant, 'message': str(w.message)} for w in caught)
        # Le rang est vérifié sur train seul, avec biais virtuel non exporté.
        augmented = np.column_stack([np.ones(len(train)), matrices[(variant, 'train')]])
        rank = int(np.linalg.matrix_rank(augmented))
        if rank != augmented.shape[1]:
            raise ValueError(f'Dépendance linéaire exacte dans {variant} avec intercept')
        manifest['representations'][variant] = {'source_features': list(SOURCE_FEATURES),
            'feature_names': processor.get_feature_names(), 'n_features': len(processor.get_feature_names()),
            'dtype': 'float64', 'intercept_in_X': False,
            'preprocessor': {'path': artifact.relative_to(root).as_posix(), 'sha256': sha256_file(artifact)},
            'fitted_samples': len(train), 'fit_partition': 'train',
            'train_rank_with_virtual_intercept': rank,
            'train_columns_with_virtual_intercept': augmented.shape[1]}
    for name, subset in partitions.items():
        y = subset.cnt.to_numpy(dtype=np.int64)
        if not np.isfinite(y).all() or not np.array_equal(y, subset.cnt.to_numpy()):
            raise ValueError('Cible altérée ou non finie')
        y_path = processed / f'common/{name}_y.npy'
        save_array(y_path, y)
        context = [{'source_row_index': int(index), 'instant': int(row.instant),
                    'dteday': row.dteday, 'hr': int(row.hr),
                    'timestamp': f'{row.dteday}T{int(row.hr):02d}:00:00'} for index, row in subset.iterrows()]
        context_path = processed / f'common/{name}_rows.json'
        write_reproducible(context_path, json_bytes({'partition': name, 'order': 'original_source_order', 'rows': context}))
        if not np.array_equal(np.load(y_path, allow_pickle=False), frame.loc[[r['source_row_index'] for r in context], 'cnt']):
            raise ValueError('Désalignement y/identifiants')
        outputs = {}
        for variant in ['V1', 'V2']:
            X_path = processed / f'{variant}/{name}.npy'
            outputs[variant] = {'path': X_path.relative_to(root).as_posix(), 'shape': list(matrices[(variant, name)].shape),
                                'sha256': sha256_file(X_path)}
        manifest['partitions'][name] = {'observations': len(subset), 'dates': split['partitions'][name],
            'matrices': outputs, 'y': {'path': y_path.relative_to(root).as_posix(), 'shape': list(y.shape), 'sha256': sha256_file(y_path)},
            'context': {'path': context_path.relative_to(root).as_posix(), 'sha256': sha256_file(context_path)},
            'aligned': True}
    write_reproducible(processed / 'manifest.json', json_bytes(manifest))
    if verify_sources(root) != before or sha256_file(split_path) != split_hash:
        raise ValueError('Sources ou frontières modifiées')
    unique_alerts = [dict(variant=variant, message=message) for variant, message in
                     dict.fromkeys((a['variant'], a['message']) for a in alerts)]
    return {'phase': 3, 'manifest': manifest, 'warnings': unique_alerts,
        'checks': {'raw_sources_unchanged': True, 'split_spec_unchanged': True,
            'fit_train_only': True, 'transform_does_not_fit': True, 'same_features_across_partitions': True,
            'reload_equivalence': True, 'deterministic_numeric_results': True, 'finite_matrices': True,
            'all_observations_preserved': True, 'X_y_context_aligned': True,
            'target_not_transformed': True, 'model_trained': False}}


def preprocessing_report(summary: dict) -> str:
    """Décrire les transformations et artefacts réellement produits, sans performance."""
    manifest = summary['manifest']
    rows = '\n'.join(f'| {name} | {part["observations"]} | '
        f'{part["matrices"]["V1"]["shape"]} | {part["matrices"]["V2"]["shape"]} | {part["y"]["shape"]} |'
        for name, part in manifest['partitions'].items())
    features = '\n'.join(f'### {variant}\n\n```text\n' + '\n'.join(rep['feature_names']) + '\n```\n'
                         for variant, rep in manifest['representations'].items())
    alerts = '\n'.join(f'- {item["variant"]} : {item["message"]}' for item in summary['warnings'])
    return rf'''# Préparation des données — phase 3

## Périmètre et séparation physique

Les sept variables sources restent season, hr, workingday, weathersit, temp, hum,
windspeed. casual/registered/cnt/instant/yr/dteday sont interdits dans X.
cnt reste la cible entière, en locations/heure, sans normalisation. day.csv ne
contribue à aucun prédicteur ; seule son intégrité est vérifiée.
Les frontières de config/split_spec.json sont appliquées **sans recalcul**,
comparées à celles enregistrées avant l'EDA ; son SHA-256 reste inchangé.
Tous les enregistrements restent présents : extrêmes conservés, aucune imputation
des heures absentes, aucune conversion Celsius/vent ou correction DST.

| Partition | Observations | X V1 | X V2 | y commun |
| --- | --- | --- | --- | --- |
{rows}

Les lignes restent dans l'ordre source. Les fichiers common/*_rows.json associent
chaque position de matrice à source_row_index (base 0), instant, dteday, hr et
timestamp naïf. Les cibles et contextes ne sont stockés qu'une fois pour V1/V2.

## Formules et choix d'encodage

Standardisation : `z_j = (x_j − μ_j) / s_j`, où

`μ_j = (1/n_train) Σ_i x_ij` et
`σ_j = sqrt((1/n_train) Σ_i (x_ij − μ_j)²)`.
Les expressions LaTeX complètes sont aussi présentées dans le notebook exécuté.

Écart-type **population ddof=0**, distinct du descriptif échantillonnal ddof=1 de
l'EDA. Les paramètres numériques et supports catégoriels sont appris uniquement
sur X_train. Si toutes les valeurs d'une variable sont identiques, s=0 est détecté
explicitement, la moyenne prend cette valeur et l'échelle utilisée est 1 : les
valeurs d'entraînement deviennent 0, sans division par zéro. Une valeur future
différente conserve cette échelle et produit un avertissement d'extrapolation.

One-Hot : `d_{{j,k}}(x) = 1[x_j = k]`. La plus petite catégorie **observée sur train**
sert de référence. Sur les sources actuelles : season=1, weathersit=1 et hr=0.
Leur indicateur est omis, en anticipation du biais séparé du futur modèle.
Les catégories absentes de train ne sont jamais inventées comme apprises.

- **V1** : season/weathersit One-Hot avec référence ; hr, temp, hum, windspeed
  standardisées ; workingday binaire intact. **11 colonnes**, sans intercept.
- **V2** : season/weathersit et hr One-Hot avec référence ; temp/hum/windspeed
  standardisées ; workingday binaire ; **23 interactions** horaires.
  **56 colonnes**, sans intercept, aucune supériorité revendiquée.

Interactions V2 : (d_{{hr,h}} ×  workingday), h=1,...,23, sans interaction
pour h=0. Le coefficient principal workingday décrira ultérieurement la différence
à l'heure de référence ; les interactions permettront les autres différences.
Inclure les 24 interactions avec workingday créerait une somme égale à workingday.
Les omettre à la référence évite cette dépendance exacte. La représentation reste
linéaire en coefficients futurs, bien que les fonctions des entrées incluent des
interactions. Aucun coefficient ni biais n'est ajusté ici.

Rang de la matrice train augmentée d'un biais **virtuel non exporté** :
V1 {manifest['representations']['V1']['train_rank_with_virtual_intercept']}/12,
V2 {manifest['representations']['V2']['train_rank_with_virtual_intercept']}/57.
Ce contrôle structurel n'est pas un entraînement de régression.

## Ordre exact des features

{features}

## Contrat de transformation et inférence

BikeSharePreprocessor expose fit, transform, fit_transform, get_feature_names,
save et load. Il exige un DataFrame avec exactement les sept champs nommés.
Colonnes permutées acceptées et remappées ; ordre des observations conservé.
Catégories : type entier requis, booléens refusés. Continus : nombres réels finis,
pas de chaîne numérique ni conversion implicite d'unité. Champs supplémentaires,
valeurs manquantes, NaN/Infinity et valeurs hors domaines sont refusés.

transform avant fit est refusé. Catégorie valide mais absente de train : avertissement
et ValueError explicite, sans assimilation à la référence. Catégorie rare observée
(support train <20) : acceptée avec PreprocessingWarning. weathersit=4 reste
apprise sur ses trois lignes, sans garantie de fiabilité. Continu valide dans
[0,1] mais hors intervalle train : accepté avec avertissement, sans clipping.
L'état appris ne change pas pendant transform, y compris sur une seule ligne.
Le mode météo (observée/prévue/scénario) demeure un contexte de requête à gérer
par la future application, sans devenir une huitième feature.

```python
import pandas as pd
from src.preprocessing import BikeSharePreprocessor

processor = BikeSharePreprocessor.load('models/preprocessors/v2.json')
# observation : dictionnaire des sept champs respectant le contrat source.
X_one = processor.transform(pd.DataFrame([observation]))
names = processor.get_feature_names()
```

## Artefacts et reproductibilité

- models/preprocessors/v1.json et v2.json : paramètres, catégories, effectifs,
  références, ordre des colonnes, version 1.0 ; **aucun modèle entraîné**.
- data/processed/V1 et V2 : train.npy, validation.npy, test.npy, float64.
- data/processed/common : trois cibles *_y.npy int64 et trois contextes *_rows.json.
- data/processed/manifest.json : formes, noms, ordre, types, versions, frontières,
  provenance, SHA-256 des sources, preprocessors et fichiers préparés.

Lecture NumPy avec allow_pickle=False ; JSON strict et transparent, aucun pickle.
Les NPY/JSON numériques sont déterministes en octets. Une relance confirme un
artefact identique et refuse une dérive silencieuse d'un artefact existant.
Le script compare un second fit indépendant et la transformation rechargée ;
les résultats sont exactement identiques, sans réajustement sur validation/test.
Aucune moyenne/dispersion du test n'est calculée pour sélectionner les paramètres.
Les avertissements de transformation sont des diagnostics de domaine, jamais
une raison de réajuster le pipeline sur les observations futures.

```powershell
.\.venv\Scripts\python.exe scripts/run_preprocessing.py
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py --historical-scope
```

La dernière commande vérifie volontairement l'ancien périmètre sans EDA ni
preprocessing et doit signaler ces livrables ultérieurs. L'audit permanent par
défaut conserve empreintes, CRC, qualité, dictionnaire, features, documentation,
protection Git et préservation des entrées ; il autorise l'avancement du projet.

## Avertissements réellement observés

{alerts}

## Extensions et limites

Les candidates mnth/holiday/weekday, l'alternative atemp à temp et l'encodage
cyclique alternatif ne sont **pas activés**. Les variantes, les étapes numériques
et les indicateurs sont centralisés dans la classe ; une extension nécessitera
une nouvelle version du contrat/état, des tests et une comparaison sur validation.
Ne pas empiler automatiquement One-Hot et cyclique ni temp et atemp.
Les supports rares et la généralisation restent limités ; les ambiguïtés de
saisons, unités physiques et fuseau restent celles de la phase 1. V2 sera une
candidate à comparer, sans métrique, modèle ou gain inventé. Arrêt après phase 3.
'''
