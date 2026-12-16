# Préparation des données — phase 3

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
| train | 12163 | [12163, 11] | [12163, 56] | [12163] |
| validation | 2616 | [2616, 11] | [2616, 56] | [2616] |
| test | 2600 | [2600, 11] | [2600, 56] | [2600] |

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

One-Hot : `d_{j,k}(x) = 1[x_j = k]`. La plus petite catégorie **observée sur train**
sert de référence. Sur les sources actuelles : season=1, weathersit=1 et hr=0.
Leur indicateur est omis, en anticipation du biais séparé du futur modèle.
Les catégories absentes de train ne sont jamais inventées comme apprises.

- **V1** : season/weathersit One-Hot avec référence ; hr, temp, hum, windspeed
  standardisées ; workingday binaire intact. **11 colonnes**, sans intercept.
- **V2** : season/weathersit et hr One-Hot avec référence ; temp/hum/windspeed
  standardisées ; workingday binaire ; **23 interactions** horaires.
  **56 colonnes**, sans intercept, aucune supériorité revendiquée.

Interactions V2 : (d_{hr,h} ×  workingday), h=1,...,23, sans interaction
pour h=0. Le coefficient principal workingday décrira ultérieurement la différence
à l'heure de référence ; les interactions permettront les autres différences.
Inclure les 24 interactions avec workingday créerait une somme égale à workingday.
Les omettre à la référence évite cette dépendance exacte. La représentation reste
linéaire en coefficients futurs, bien que les fonctions des entrées incluent des
interactions. Aucun coefficient ni biais n'est ajusté ici.

Rang de la matrice train augmentée d'un biais **virtuel non exporté** :
V1 12/12,
V2 57/57.
Ce contrôle structurel n'est pas un entraînement de régression.

## Ordre exact des features

### V1

```text
season_2
season_3
season_4
hr
workingday
weathersit_2
weathersit_3
weathersit_4
temp
hum
windspeed
```

### V2

```text
season_2
season_3
season_4
hr_1
hr_2
hr_3
hr_4
hr_5
hr_6
hr_7
hr_8
hr_9
hr_10
hr_11
hr_12
hr_13
hr_14
hr_15
hr_16
hr_17
hr_18
hr_19
hr_20
hr_21
hr_22
hr_23
workingday
weathersit_2
weathersit_3
weathersit_4
temp
hum
windspeed
hr_1_x_workingday
hr_2_x_workingday
hr_3_x_workingday
hr_4_x_workingday
hr_5_x_workingday
hr_6_x_workingday
hr_7_x_workingday
hr_8_x_workingday
hr_9_x_workingday
hr_10_x_workingday
hr_11_x_workingday
hr_12_x_workingday
hr_13_x_workingday
hr_14_x_workingday
hr_15_x_workingday
hr_16_x_workingday
hr_17_x_workingday
hr_18_x_workingday
hr_19_x_workingday
hr_20_x_workingday
hr_21_x_workingday
hr_22_x_workingday
hr_23_x_workingday
```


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

- V1 : Catégories rares apprises sur train : weathersit=4 (n=3)
- V1 : weathersit : support rare 4 (n_train=3)
- V1 : temp : 2 valeurs dans [0,1] mais hors intervalle train [0.02, 0.96]
- V2 : Catégories rares apprises sur train : weathersit=4 (n=3)
- V2 : weathersit : support rare 4 (n_train=3)
- V2 : temp : 2 valeurs dans [0,1] mais hors intervalle train [0.02, 0.96]

## Extensions et limites

Les candidates mnth/holiday/weekday, l'alternative atemp à temp et l'encodage
cyclique alternatif ne sont **pas activés**. Les variantes, les étapes numériques
et les indicateurs sont centralisés dans la classe ; une extension nécessitera
une nouvelle version du contrat/état, des tests et une comparaison sur validation.
Ne pas empiler automatiquement One-Hot et cyclique ni temp et atemp.
Les supports rares et la généralisation restent limités ; les ambiguïtés de
saisons, unités physiques et fuseau restent celles de la phase 1. V2 sera une
candidate à comparer, sans métrique, modèle ou gain inventé. Arrêt après phase 3.

## Validation finale exécutée

**Phase 3 : PASS**, UTC 2026-12-16T11:42:01.947212+00:00.

| Vérification | Commande assainie | Code | Code attendu | Statut |
| --- | --- | --- | --- | --- |
| preprocessing | `.\.venv\Scripts\python.exe .\scripts\run_preprocessing.py` | 0 | 0 | PASS |
| permanent_audit | `.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py` | 0 | 0 | PASS |
| historical_scope | `.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py --historical-scope` | 1 | 1 | PASS |
| notebook | `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand --ExecutePreprocessor.timeout=180 --KernelManager.ip=127.0.0.1 notebooks/02_preprocessing.ipynb` | 0 | 0 | PASS |
| pytest | `.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.phase3-validation/full-tmp -o cache_dir=.venv/.phase3-validation/full-cache` | 0 | 0 | PASS |
| pip_check | `.\.venv\Scripts\python.exe -m pip check` | 0 | 0 | PASS |

La préparation a été relancée depuis un autre répertoire. Les chemins personnels
sont remplacés par `.` dans le tableau, où `.` désigne la racine du projet.
Les artefacts NPY/JSON sont identiques à la première exécution : leurs écritures
refusent tout contenu différent. Le manifeste et ses fichiers ont été relus et
leurs formes, types, identifiants, timestamps, cibles et empreintes revérifiés.
Les paramètres ont aussi été comparés directement aux données train originales.

### Paramètres numériques réellement appris sur train

| Version | Variable | Moyenne | Échelle (sigma ddof=0) | Min train | Max train |
| --- | --- | --- | --- | --- | --- |
| V1 | hr | 11.5591548138 | 6.91045240121 | 0.0 | 23.0 |
| V1 | hum | 0.62717750555 | 0.200279259891 | 0.0 | 1.0 |
| V1 | temp | 0.468086820686 | 0.188534938487 | 0.02 | 0.96 |
| V1 | windspeed | 0.196175910548 | 0.125058196987 | 0.0 | 0.8507 |
| V2 | hum | 0.62717750555 | 0.200279259891 | 0.0 | 1.0 |
| V2 | temp | 0.468086820686 | 0.188534938487 | 0.02 | 0.96 |
| V2 | windspeed | 0.196175910548 | 0.125058196987 | 0.0 | 0.8507 |

**182 tests réussis : 170 anciens et 12 nouveaux**, aucun échec/skip/xfail.
Les cas fictifs couvrent encodage, standardisation, constantes, types/domaines,
catégories non apprises, avertissements, interactions, frontières/alignement,
absence de fuite depuis le futur, sérialisation, inférence unitaire, déterminisme
et distinction entre intégrité permanente et périmètre historique. Aucun ancien
fichier de test modifié, aucune assertion utile supprimée ou échec masqué.

Notebook : **6 cellules de code exécutées sur 12 cellules**,
kernel bikeshare-demand, zéro erreur, résultats rechargés identiques aux matrices,
aucune cible test affichée. Kernel lié à 127.0.0.1 et arrêté ; zéro processus de
validation restant. Les avertissements PyZMQ Windows (repli selector) et transport
TCP non chiffré sont conservés, sans désactivation de sécurité ni serveur public.

Sortie complète de pip check :

```text
No broken requirements found.
```

12 dépendances directes et **146 versions applicatives inchangées**, 147
distributions avec pip, toutes dans .venv. Requirements et verrou conservés.
**75 anciens fichiers protégés** inchangés, incluant les cinq sources, split_spec,
les rapports/notebook EDA, figures et anciens tests. Les 21 règles permanentes
sont conservées en octets. Les seules modifications antérieures sont AGENTS.md
(périmètre), README, contrat documentaire (mise en œuvre), validateur historique
(évolution demandée) et .gitattributes (extensions de protection).

La protection -text couvre désormais aussi dataset_metadata.json, les états JSON
et tous les fichiers préparés pour préserver les SHA-256 sous core.autocrlf.
Aucune configuration Git globale modifiée. Les nouveaux livrables sont suivables ;
aucun commit, dépôt distant ou ajout à l'index.

### Évolution du validateur historique

Commande par défaut : **code 0**, audit permanent conforme. L'option
`--historical-scope` : **code 1 attendu**, ancien périmètre interdisant les données
préparées, notebooks, preprocessors et figures ; ces assertions restent actives
sur demande. Les contrôles de sources, CRC, qualité, dictionnaire, contrat et
protection des octets restent obligatoires dans les deux modes. Des tests
injectent un livrable futur autorisé puis une corruption source : seul le premier
est accepté par l'audit permanent. Les cibles futures ne servent à aucun fit.

### Difficultés et limites

Une notation de formule mal échappée a été corrigée sans toucher aux calculs ;
le notebook contient les expressions LaTeX complètes. Les avertissements de rareté
et d'extrapolation sont des diagnostics attendus, pas des erreurs à contourner.
La reproductibilité binaire est contrôlée localement, sans prétendre avoir testé
une reproduction sur une autre plateforme. V2 n'est pas déclarée supérieure et
aucune régression/optimisation de coefficients n'a été développée. Nettoyage des
temporaires propres à cette phase : **PASS**, dossier .venv/.phase3-validation
supprimé après contrôle de son emplacement et absence de redirection. Les 75
empreintes protégées, artefacts et règles permanentes ont été revérifiés après
nettoyage ; horodatage dans le JSON. Arrêt après phase 3.

### Sortie complète de pytest

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.phase3-validation\full-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 182 items

tests/test_data_dictionary.py::test_seventeen_unique_ordered_variables PASSED [  0%]
tests/test_data_dictionary.py::test_duplicate_names_detected PASSED      [  1%]
tests/test_data_dictionary.py::test_header_order_mismatch PASSED         [  1%]
tests/test_data_dictionary.py::test_missing_variable PASSED              [  2%]
tests/test_data_dictionary.py::test_missing_required_field PASSED        [  2%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-inconnu-s\xe9mantique] PASSED [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-continuous_normalized-s\xe9mantique] PASSED [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[category-unknown-cat\xe9gorie] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[documentation_status-MAYBE-statut] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[distinct_count-999-cardinalit\xe9] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[storage_type-float64-stockage] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[sources-value6-source] PASSED [  6%]
tests/test_data_dictionary.py::test_observed_domain_mismatch PASSED      [  7%]
tests/test_data_dictionary.py::test_categorical_codes_incomplete PASSED  [  7%]
tests/test_data_dictionary.py::test_nonexistent_example PASSED           [  8%]
tests/test_data_dictionary.py::test_example_must_match_its_record PASSED [  8%]
tests/test_data_dictionary.py::test_target_identification PASSED         [  9%]
tests/test_data_dictionary.py::test_direct_leakage_components[casual] PASSED [  9%]
tests/test_data_dictionary.py::test_direct_leakage_components[registered] PASSED [ 10%]
tests/test_data_dictionary.py::test_valid_strict_json PASSED             [ 10%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[NaN] PASSED [ 11%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[Infinity] PASSED [ 12%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[-Infinity] PASSED [ 12%]
tests/test_data_dictionary.py::test_duplicate_json_keys_rejected PASSED  [ 13%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[C:\\private\\source.csv] PASSED [ 13%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[/home/member/source.csv] PASSED [ 14%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[\\\\server\\share\\source.csv] PASSED [ 14%]
tests/test_data_dictionary.py::test_unknown_information_can_remain_null PASSED [ 15%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[season] PASSED [ 15%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[temp] PASSED [ 16%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[atemp] PASSED [ 17%]
tests/test_data_dictionary.py::test_unresolved_without_precaution_rejected PASSED [ 17%]
tests/test_data_dictionary.py::test_validation_preserves_inputs PASSED   [ 18%]
tests/test_data_dictionary.py::test_cli_returns_nonzero_on_invalid_dictionary PASSED [ 18%]
tests/test_data_inspection.py::test_conforming_dataset PASSED            [ 19%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [ 19%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [ 20%]
tests/test_data_inspection.py::test_missing_value PASSED                 [ 20%]
tests/test_data_inspection.py::test_infinite_value PASSED                [ 21%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [ 21%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [ 22%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 23%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 23%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 24%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 24%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 25%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 25%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 26%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 26%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 27%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 28%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 28%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 29%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 29%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 30%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 30%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 31%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 31%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 32%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 32%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 33%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 34%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 34%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 35%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 35%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 36%]
tests/test_dataset_phase_validation.py::test_coherent_deliverables PASSED [ 36%]
tests/test_dataset_phase_validation.py::test_missing_required_file PASSED [ 37%]
tests/test_dataset_phase_validation.py::test_metadata_hash_pinned_independently PASSED [ 37%]
tests/test_dataset_phase_validation.py::test_dictionary_specification_contradiction PASSED [ 38%]
tests/test_dataset_phase_validation.py::test_forbidden_feature PASSED    [ 39%]
tests/test_dataset_phase_validation.py::test_incoherent_split_policy PASSED [ 39%]
tests/test_dataset_phase_validation.py::test_strict_json_report_without_overwriting_sources PASSED [ 40%]
tests/test_dataset_phase_validation.py::test_documented_warning_vs_mandatory_failure PASSED [ 40%]
tests/test_dataset_phase_validation.py::test_all_inputs_preserved PASSED [ 41%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 41%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 42%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 42%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 43%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 43%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 44%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 45%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 45%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 46%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 46%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 47%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 47%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 48%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 48%]
tests/test_eda.py::test_nearest_boundaries_earliest_ties_and_complete_dates PASSED [ 49%]
tests/test_eda.py::test_split_reads_only_dates_and_ignores_target PASSED [ 50%]
tests/test_eda.py::test_split_rejects_insufficient_dates_and_invalid_calendar PASSED [ 50%]
tests/test_eda.py::test_holdout_fields_never_converted_or_analyzed PASSED [ 51%]
tests/test_eda.py::test_analysis_rejects_holdout_and_incomplete_membership PASSED [ 51%]
tests/test_eda.py::test_descriptive_statistics_and_no_categorical_correlations PASSED [ 52%]
tests/test_eda.py::test_configuration_is_not_silently_rewritten PASSED   [ 52%]
tests/test_eda.py::test_json_strict_with_undefined_correlation_and_png_export PASSED [ 53%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 53%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 54%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 54%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 55%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 57%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 57%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 58%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 59%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 59%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 60%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 60%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 61%]
tests/test_feature_spec.py::test_conforming_configuration PASSED         [ 62%]
tests/test_feature_spec.py::test_missing_required_field PASSED           [ 62%]
tests/test_feature_spec.py::test_missing_required_variable PASSED        [ 63%]
tests/test_feature_spec.py::test_unknown_feature PASSED                  [ 63%]
tests/test_feature_spec.py::test_duplicate_feature PASSED                [ 64%]
tests/test_feature_spec.py::test_overlap_between_groups PASSED           [ 64%]
tests/test_feature_spec.py::test_wrong_target PASSED                     [ 65%]
tests/test_feature_spec.py::test_target_used_as_feature PASSED           [ 65%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[casual] PASSED [ 66%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[registered] PASSED [ 67%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[instant] PASSED [ 67%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[yr] PASSED     [ 68%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[dteday] PASSED [ 68%]
tests/test_feature_spec.py::test_allowed_domain_incompatible PASSED      [ 69%]
tests/test_feature_spec.py::test_observed_domain_incompatible PASSED     [ 69%]
tests/test_feature_spec.py::test_storage_type_incompatible PASSED        [ 70%]
tests/test_feature_spec.py::test_incomplete_input_contract PASSED        [ 70%]
tests/test_feature_spec.py::test_feature_order_inconsistent PASSED       [ 71%]
tests/test_feature_spec.py::test_contract_observed_domain_incompatible PASSED [ 71%]
tests/test_feature_spec.py::test_invalid_temporal_policy[method-random] PASSED [ 72%]
tests/test_feature_spec.py::test_invalid_temporal_policy[shuffle-True] PASSED [ 73%]
tests/test_feature_spec.py::test_invalid_temporal_policy[group_by-None] PASSED [ 73%]
tests/test_feature_spec.py::test_invalid_temporal_policy[split_performed-True] PASSED [ 74%]
tests/test_feature_spec.py::test_invalid_temporal_policy[test_role-feature_selection] PASSED [ 74%]
tests/test_feature_spec.py::test_invalid_temporal_policy[target_eda_scope-full_dataset] PASSED [ 75%]
tests/test_feature_spec.py::test_invalid_temporal_policy[fix_before_target_eda-False] PASSED [ 75%]
tests/test_feature_spec.py::test_invalid_split_fractions PASSED          [ 76%]
tests/test_feature_spec.py::test_nonportable_path[C:\\member\\data.csv] PASSED [ 76%]
tests/test_feature_spec.py::test_nonportable_path[/home/member/data.csv] PASSED [ 77%]
tests/test_feature_spec.py::test_nonportable_path[\\\\server\\share\\data.csv] PASSED [ 78%]
tests/test_feature_spec.py::test_premature_parameters_rejected[mean_] PASSED [ 78%]
tests/test_feature_spec.py::test_premature_parameters_rejected[scaler_mean] PASSED [ 79%]
tests/test_feature_spec.py::test_premature_parameters_rejected[fitted_categories] PASSED [ 79%]
tests/test_feature_spec.py::test_premature_parameters_rejected[preprocessing_parameters] PASSED [ 80%]
tests/test_feature_spec.py::test_premature_parameters_rejected[coefficients] PASSED [ 80%]
tests/test_feature_spec.py::test_target_components_leakage_rule PASSED   [ 81%]
tests/test_feature_spec.py::test_preprocessing_must_fit_train_only PASSED [ 81%]
tests/test_feature_spec.py::test_unseen_category_not_claimed_learned PASSED [ 82%]
tests/test_feature_spec.py::test_date_context_separate PASSED            [ 82%]
tests/test_feature_spec.py::test_raw_and_processed_outputs_distinguished PASSED [ 83%]
tests/test_feature_spec.py::test_no_uncomputed_uncertainty_promised PASSED [ 84%]
tests/test_feature_spec.py::test_both_models_linear_in_coefficients PASSED [ 84%]
tests/test_feature_spec.py::test_v1_weather_codes_categorical PASSED     [ 85%]
tests/test_feature_spec.py::test_unknown_unit_may_remain_null PASSED     [ 85%]
tests/test_feature_spec.py::test_real_csv_header_mismatch PASSED         [ 86%]
tests/test_feature_spec.py::test_valid_strict_json PASSED                [ 86%]
tests/test_feature_spec.py::test_validation_preserves_configuration PASSED [ 87%]
tests/test_feature_spec.py::test_cli_failure_returns_nonzero PASSED      [ 87%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 88%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 89%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 89%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 90%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 90%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 91%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 91%]
tests/test_manim_environment.py::test_video_components PASSED            [ 92%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 92%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [ 93%]
tests/test_preprocessing.py::test_encoding_stable_order_and_forbidden_columns PASSED [ 93%]
tests/test_preprocessing.py::test_train_standardization_and_binary_indicators PASSED [ 94%]
tests/test_preprocessing.py::test_constant_numerical_feature_and_future_warning PASSED [ 95%]
tests/test_preprocessing.py::test_transform_requires_fit PASSED          [ 95%]
tests/test_preprocessing.py::test_invalid_inputs_and_no_implicit_coercion PASSED [ 96%]
tests/test_preprocessing.py::test_valid_but_unseen_category_rejected PASSED [ 96%]
tests/test_preprocessing.py::test_single_observation_rare_and_observed_range_warning PASSED [ 97%]
tests/test_preprocessing.py::test_hour_workingday_interactions_and_reference PASSED [ 97%]
tests/test_preprocessing.py::test_partitions_preserve_alignment_and_reject_overlap PASSED [ 98%]
tests/test_preprocessing.py::test_future_changes_do_not_influence_train_parameters PASSED [ 98%]
tests/test_preprocessing.py::test_serialization_reload_determinism_and_copy_isolation PASSED [ 99%]
tests/test_preprocessing.py::test_permanent_audit_and_explicit_historical_scope PASSED [100%]

============================ 182 passed in 19.99s =============================
```
