# Analyse exploratoire — phase 2

## Périmètre et protection temporelle

Exécution UTC : 2026-12-16T01:28:43.427333+00:00. Données UCI Bike Sharing 275,
Washington D.C. 2011–2012, licence CC BY 4.0 ; attribution dans docs/dataset.md.
Toutes les statistiques et figures ci-dessous portent sur **train uniquement**.
Les dates/effectifs quotidiens seuls fixent les frontières, avant les calculs sur
cnt ou les features. Coupures les plus proches des cumuls 70 % et 85 %, égalités
départagées vers la date la plus ancienne, trois ensembles non vides.

| Partition | Début | Fin | n | Proportion |
| --- | --- | --- | --- | --- |
| train | 2011-01-01 | 2012-05-26 | 12163 | 69.9868% |
| validation | 2012-05-27 | 2012-09-12 | 2616 | 15.0526% |
| test | 2012-09-13 | 2012-12-31 | 2600 | 14.9606% |

Configuration : config/split_spec.json, liée au SHA-256 de hour.csv. Les dates
ne se chevauchent pas et les 17 379 lignes sont couvertes une fois. Les cibles de
validation/test ne sont ni décrites ni utilisées ; leurs tailles et dates servent
uniquement à contrôler la séparation. Aucun dataset découpé exporté.

## Statistiques descriptives de train

12163 observations, 17 colonnes sources ; types détaillés dans le JSON.
instant/yr/casual/registered sont exclus des analyses de pertinence statistique.
Les codes catégoriels ne sont pas traités comme des variables continues.
Les quatre variables météo conservent leur échelle normalisée d'origine.

| Variable | n | Min | Q1 | Médiane | Moyenne | Q3 | Écart-type | Max | Asymétrie |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| temp | 12163 | 0.0200 | 0.3200 | 0.4600 | 0.4681 | 0.6200 | 0.1885 | 0.9600 | 0.0958 |
| atemp | 12163 | 0.0000 | 0.3030 | 0.4545 | 0.4509 | 0.5909 | 0.1695 | 1.0000 | 0.0065 |
| hum | 12163 | 0.0000 | 0.4700 | 0.6200 | 0.6272 | 0.7900 | 0.2003 | 1.0000 | -0.1115 |
| windspeed | 12163 | 0.0000 | 0.1045 | 0.1940 | 0.1962 | 0.2836 | 0.1251 | 0.8507 | 0.5671 |
| cnt | 12163 | 1.0000 | 34.0000 | 119.0000 | 159.9423 | 234.0000 | 152.5901 | 957.0000 | 1.2839 |

Écart-type échantillonnal (ddof=1), quartiles pandas par interpolation linéaire,
asymétrie empirique corrigée. Pour cnt : 382 observations
hors bornes de Tukey [-266.00, 534.00].
Ces valeurs sont des extrêmes statistiques, pas des erreurs démontrées. Aucune
ligne supprimée, valeur transformée ou imputation produite.
L'asymétrie de cnt vaut 1.284 : la queue droite et la moyenne
supérieure à la médiane justifient de présenter les deux mesures. Pour windspeed,
86 valeurs dépassent les bornes
de Tukey, tout en restant dans le domaine source autorisé.

## Relations quantitatives et redondances

| Variable | Pearson avec cnt | Spearman avec cnt |
| --- | --- | --- |
| temp | 0.3993 | 0.4159 |
| atemp | 0.3987 | 0.4166 |
| hum | -0.3008 | -0.3275 |
| windspeed | 0.0945 | 0.1233 |

Les températures présentent une association marginale positive avec cnt,
l'humidité une association négative. Le vent a une corrélation marginale faible
et positive dans cet échantillon : ne pas en déduire qu'il favorise causalement
les locations ou qu'il est inutile au modèle.

temp/atemp : Pearson **0.9918** sur train. Leur redondance potentielle justifie
une comparaison progressive temp seule / atemp seule en validation, sans ajouter
automatiquement les deux. Les profils par classes des figures sont descriptifs,
pas des features calculées ni des courbes de régression ajustées. Une corrélation
marginale faible ne suffit pas à éliminer une variable : heure, saison et autres
facteurs peuvent modifier ou confondre les relations. Aucune conclusion causale.
La dispersion et les différences entre moyennes par classes invitent à étudier
des effets non affines, sans prouver leur forme fonctionnelle ou leur utilité prédictive.

## Groupes catégoriels et effectifs

| Variable | Code | n | Moyenne cnt | Médiane cnt |
| --- | --- | --- | --- | --- |
| weathersit | 1 | 7936 | 173.78 | 135.00 |
| weathersit | 2 | 3144 | 148.07 | 112.00 |
| weathersit | 3 | 1080 | 93.07 | 55.00 |
| weathersit | 4 | 3 | 74.33 | 36.00 |
| season | 1 | 3980 | 113.25 | 77.00 |
| season | 2 | 3809 | 196.60 | 155.00 |
| season | 3 | 2240 | 187.34 | 163.00 |
| season | 4 | 2134 | 152.83 | 127.00 |
| workingday | 0 | 3835 | 154.68 | 98.00 |
| workingday | 1 | 8328 | 162.36 | 128.00 |
| holiday | 0 | 11830 | 160.74 | 120.00 |
| holiday | 1 | 333 | 131.44 | 90.00 |
| weekday | 0 | 1734 | 153.04 | 96.00 |
| weekday | 1 | 1735 | 154.50 | 119.00 |
| weekday | 2 | 1723 | 164.28 | 127.00 |
| weekday | 3 | 1731 | 154.88 | 117.00 |
| weekday | 4 | 1729 | 164.90 | 132.00 |
| weekday | 5 | 1743 | 167.30 | 140.00 |
| weekday | 6 | 1768 | 160.67 | 105.50 |
| mnth | 1 | 1429 | 94.42 | 66.00 |
| mnth | 2 | 1341 | 112.87 | 82.00 |
| mnth | 3 | 1473 | 155.41 | 104.00 |
| mnth | 4 | 1437 | 187.26 | 136.00 |
| mnth | 5 | 1368 | 218.65 | 185.00 |
| mnth | 6 | 720 | 199.32 | 174.00 |
| mnth | 7 | 744 | 189.97 | 163.50 |
| mnth | 8 | 731 | 186.99 | 164.00 |
| mnth | 9 | 717 | 177.71 | 154.00 |
| mnth | 10 | 743 | 166.23 | 133.00 |
| mnth | 11 | 719 | 142.10 | 116.00 |
| mnth | 12 | 741 | 117.84 | 93.00 |

weathersit : effectifs train {'1': 7936, '2': 3144, '3': 1080, '4': 3}. Les catégories absentes ou très rares
ne permettent pas une conclusion robuste ; aucune fusion ou suppression.
Saisons : codes 1–4 inchangés ; hiver/printemps/été/automne sont des interprétations
empiriques, le Readme restant contradictoire. Les tableaux détaillent le support.
Les mois, saisons et années ne sont pas représentés en durées égales : éviter
d'attribuer leurs différences uniquement au calendrier. Les fériés sont ceux du
contexte historique DC, sans calendrier local de remplacement.

## Structure temporelle et pointes observées

Heures dont les moyennes sont les plus élevées sur train :

- Jours non ouvrables : 13 h : 318.0 locations/h (n=161); 15 h : 312.9 locations/h (n=161); 14 h : 312.8 locations/h (n=161).
- Jours ouvrables : 17 h : 441.8 locations/h (n=351); 18 h : 416.4 locations/h (n=350); 8 h : 402.4 locations/h (n=349).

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
.\.venv\Scripts\python.exe scripts/run_eda.py
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand notebooks/01_eda.ipynb
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

Le notebook réutilise src/eda.py et compare ses résultats au rapport JSON. Les
figures PNG sont exportées à 300 DPI ; aucun échantillonnage aléatoire des données.
Le script refuse une dérive des frontières et vérifie les cinq sources avant/après.
Le validateur global de phase 1 décrit un état historique sans EDA : ses contrôles
de périmètre sur src/notebooks/figures ne constituent plus un contrôle de phase 2.
Son code et les 162 anciens tests restent conservés, sans masquer un échec.

## Figures (train uniquement)

### 01_target_distribution

![01_target_distribution](figures/eda/01_target_distribution.png)

### 02_weather_distributions

![02_weather_distributions](figures/eda/02_weather_distributions.png)

### 03_category_coverage

![03_category_coverage](figures/eda/03_category_coverage.png)

### 04_quantitative_correlations

![04_quantitative_correlations](figures/eda/04_quantitative_correlations.png)

### 05_weather_target_relations

![05_weather_target_relations](figures/eda/05_weather_target_relations.png)

### 06_categorical_target

![06_categorical_target](figures/eda/06_categorical_target.png)

### 07_hourly_profiles

![07_hourly_profiles](figures/eda/07_hourly_profiles.png)

### 08_calendar_profiles

![08_calendar_profiles](figures/eda/08_calendar_profiles.png)

### 09_training_chronology

![09_training_chronology](figures/eda/09_training_chronology.png)

### 10_hour_weekday_heatmap

![10_hour_weekday_heatmap](figures/eda/10_hour_weekday_heatmap.png)

### 11_seasonal_hourly_profiles

![11_seasonal_hourly_profiles](figures/eda/11_seasonal_hourly_profiles.png)

### 12_temp_atemp_comparison

![12_temp_atemp_comparison](figures/eda/12_temp_atemp_comparison.png)


## Validation finale réellement exécutée

**Phase 2 : PASS**, UTC 2026-12-16T01:32:21.292632+00:00.

| Vérification | Commande (racine personnelle remplacée par .) | Code | Résultat |
| --- | --- | --- | --- |
| eda | `.\.venv\Scripts\python.exe .\scripts\run_eda.py` | 0 | PASS |
| notebook | `.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand --ExecutePreprocessor.timeout=180 --KernelManager.ip=127.0.0.1 notebooks/01_eda.ipynb` | 0 | PASS |
| pytest | `.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.phase2-validation/final-tmp -o cache_dir=.venv/.phase2-validation/final-cache` | 0 | PASS |
| pip_check | `.\.venv\Scripts\python.exe -m pip check` | 0 | PASS |

L'EDA a aussi été exécutée depuis un répertoire temporaire distinct ; dans les
commandes assainies, `.` représente la racine même lorsque cwd diffère.
Notebook : **7 cellules de code exécutées**, zéro erreur ; kernel
**bikeshare-demand**, boucle locale explicitement vérifiée. Les **12 images
intégrées correspondent octet pour octet** aux PNG finaux. Les résultats
recalculés concordent exactement avec eda_summary.json.

Suite complète : **170 passed in 12.28s**, dont **162 anciens + 8 nouveaux**,
zéro échec/skip/xfail. Les huit tests couvrent les frontières et égalités, lecture
des dates seules, cas invalides, holdouts empoisonnés jamais convertis, rejet des
lignes hors train, statistiques connues, refus de dérive du split et JSON/PNG.
Les anciens fichiers de tests sont conservés sans modification.

Sortie pip check complète :

```text
No broken requirements found.
```

**146 versions applicatives inchangées**, 12 dépendances directes, 147 distributions
avec pip ; origines dans .venv et verrou identique. **59 fichiers protégés**
inchangés, dont les cinq sources, anciens tests/rapports, dictionnaires, spécification
des features et requirements. Les 21 règles permanentes sont conservées en octets.
Git : aucun commit/remote/index ; sources -text et nouveaux livrables suivables.
data/processed reste vide hors .gitkeep ; aucun modèle ni preprocessing ajusté.

### Contrôle historique de phase 1 et difficultés réelles

Le validateur 1.5 a été relancé, code **1** : son contrôle
architecture_et_perimetre signale notebooks, reports/figures et src/eda.py.
Il impose l'état antérieur sans EDA. Les autres contrôles passent. Cette incompatibilité
de périmètre est signalée ici et dans README, sans modifier ce script ni masquer
un test. Les 162 anciens tests réussissent toujours.

Trois ajustements visuels : effectifs mensuels, étiquettes chronologiques et
saisonnières. Les figures et le notebook ont été régénérés puis vérifiés.
Une capture cp1252 a été corrigée par un encodage UTF-8 limité au processus.
L'exécution Jupyter émet deux avertissements non bloquants : repli Proactor vers
un thread selector sous Windows et transport TCP du kernel sans chiffrement.
Le kernel est explicitement lié à 127.0.0.1, vérifié depuis le notebook, puis arrêté ;
aucun serveur Jupyter public ni désactivation de sécurité. La lecture CIM, refusée
dans le bac à sable, réussit hors bac à sable : **zéro processus de validation restant**.

Nettoyage des seuls temporaires de phase 2 : **PASS**, dossier
`.venv/.phase2-validation` supprimé après vérification des chemins et absence
de redirection. Les 59 fichiers protégés ont été revérifiés après nettoyage.
État final horodaté dans le JSON.
Arrêt après 2.5 ; aucune phase 3 commencée.

### Inventaire des PNG validés

| Figure | Octets | Pixels | DPI | Statut |
| --- | --- | --- | --- | --- |
| reports/figures/eda/01_target_distribution.png | 155192 | 3575 × 1539 | 300 | PASS |
| reports/figures/eda/02_weather_distributions.png | 274903 | 3579 × 2421 | 300 | PASS |
| reports/figures/eda/03_category_coverage.png | 304916 | 3876 × 2421 | 300 | PASS |
| reports/figures/eda/04_quantitative_correlations.png | 286157 | 3815 × 1833 | 300 | PASS |
| reports/figures/eda/05_weather_target_relations.png | 2068088 | 3579 × 2715 | 300 | PASS |
| reports/figures/eda/06_categorical_target.png | 384042 | 4767 × 3009 | 300 | PASS |
| reports/figures/eda/07_hourly_profiles.png | 366879 | 3876 × 1686 | 300 | PASS |
| reports/figures/eda/08_calendar_profiles.png | 243318 | 3876 × 1686 | 300 | PASS |
| reports/figures/eda/09_training_chronology.png | 621114 | 3876 × 2715 | 300 | PASS |
| reports/figures/eda/10_hour_weekday_heatmap.png | 589047 | 3525 × 2660 | 300 | PASS |
| reports/figures/eda/11_seasonal_hourly_profiles.png | 391679 | 3827 × 1833 | 300 | PASS |
| reports/figures/eda/12_temp_atemp_comparison.png | 343951 | 3876 × 1686 | 300 | PASS |

### Sortie complète de pytest

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.phase2-validation\final-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 170 items

tests/test_data_dictionary.py::test_seventeen_unique_ordered_variables PASSED [  0%]
tests/test_data_dictionary.py::test_duplicate_names_detected PASSED      [  1%]
tests/test_data_dictionary.py::test_header_order_mismatch PASSED         [  1%]
tests/test_data_dictionary.py::test_missing_variable PASSED              [  2%]
tests/test_data_dictionary.py::test_missing_required_field PASSED        [  2%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-inconnu-s\xe9mantique] PASSED [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-continuous_normalized-s\xe9mantique] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[category-unknown-cat\xe9gorie] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[documentation_status-MAYBE-statut] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[distinct_count-999-cardinalit\xe9] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[storage_type-float64-stockage] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[sources-value6-source] PASSED [  7%]
tests/test_data_dictionary.py::test_observed_domain_mismatch PASSED      [  7%]
tests/test_data_dictionary.py::test_categorical_codes_incomplete PASSED  [  8%]
tests/test_data_dictionary.py::test_nonexistent_example PASSED           [  8%]
tests/test_data_dictionary.py::test_example_must_match_its_record PASSED [  9%]
tests/test_data_dictionary.py::test_target_identification PASSED         [ 10%]
tests/test_data_dictionary.py::test_direct_leakage_components[casual] PASSED [ 10%]
tests/test_data_dictionary.py::test_direct_leakage_components[registered] PASSED [ 11%]
tests/test_data_dictionary.py::test_valid_strict_json PASSED             [ 11%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[NaN] PASSED [ 12%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[Infinity] PASSED [ 12%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[-Infinity] PASSED [ 13%]
tests/test_data_dictionary.py::test_duplicate_json_keys_rejected PASSED  [ 14%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[C:\\private\\source.csv] PASSED [ 14%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[/home/member/source.csv] PASSED [ 15%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[\\\\server\\share\\source.csv] PASSED [ 15%]
tests/test_data_dictionary.py::test_unknown_information_can_remain_null PASSED [ 16%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[season] PASSED [ 17%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[temp] PASSED [ 17%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[atemp] PASSED [ 18%]
tests/test_data_dictionary.py::test_unresolved_without_precaution_rejected PASSED [ 18%]
tests/test_data_dictionary.py::test_validation_preserves_inputs PASSED   [ 19%]
tests/test_data_dictionary.py::test_cli_returns_nonzero_on_invalid_dictionary PASSED [ 20%]
tests/test_data_inspection.py::test_conforming_dataset PASSED            [ 20%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [ 21%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [ 21%]
tests/test_data_inspection.py::test_missing_value PASSED                 [ 22%]
tests/test_data_inspection.py::test_infinite_value PASSED                [ 22%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [ 23%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [ 24%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 24%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 25%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 25%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 26%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 27%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 27%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 28%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 28%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 29%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 30%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 30%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 31%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 31%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 32%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 32%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 33%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 34%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 34%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 35%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 35%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 36%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 37%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 37%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 38%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 38%]
tests/test_dataset_phase_validation.py::test_coherent_deliverables PASSED [ 39%]
tests/test_dataset_phase_validation.py::test_missing_required_file PASSED [ 40%]
tests/test_dataset_phase_validation.py::test_metadata_hash_pinned_independently PASSED [ 40%]
tests/test_dataset_phase_validation.py::test_dictionary_specification_contradiction PASSED [ 41%]
tests/test_dataset_phase_validation.py::test_forbidden_feature PASSED    [ 41%]
tests/test_dataset_phase_validation.py::test_incoherent_split_policy PASSED [ 42%]
tests/test_dataset_phase_validation.py::test_strict_json_report_without_overwriting_sources PASSED [ 42%]
tests/test_dataset_phase_validation.py::test_documented_warning_vs_mandatory_failure PASSED [ 43%]
tests/test_dataset_phase_validation.py::test_all_inputs_preserved PASSED [ 44%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 44%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 45%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 45%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 46%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 47%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 47%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 48%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 48%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 49%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 50%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 50%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 51%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 51%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 52%]
tests/test_eda.py::test_nearest_boundaries_earliest_ties_and_complete_dates PASSED [ 52%]
tests/test_eda.py::test_split_reads_only_dates_and_ignores_target PASSED [ 53%]
tests/test_eda.py::test_split_rejects_insufficient_dates_and_invalid_calendar PASSED [ 54%]
tests/test_eda.py::test_holdout_fields_never_converted_or_analyzed PASSED [ 54%]
tests/test_eda.py::test_analysis_rejects_holdout_and_incomplete_membership PASSED [ 55%]
tests/test_eda.py::test_descriptive_statistics_and_no_categorical_correlations PASSED [ 55%]
tests/test_eda.py::test_configuration_is_not_silently_rewritten PASSED   [ 56%]
tests/test_eda.py::test_json_strict_with_undefined_correlation_and_png_export PASSED [ 57%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 57%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 58%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 59%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 60%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 60%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 61%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 61%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 62%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 62%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 63%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 64%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 64%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 65%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 65%]
tests/test_feature_spec.py::test_conforming_configuration PASSED         [ 66%]
tests/test_feature_spec.py::test_missing_required_field PASSED           [ 67%]
tests/test_feature_spec.py::test_missing_required_variable PASSED        [ 67%]
tests/test_feature_spec.py::test_unknown_feature PASSED                  [ 68%]
tests/test_feature_spec.py::test_duplicate_feature PASSED                [ 68%]
tests/test_feature_spec.py::test_overlap_between_groups PASSED           [ 69%]
tests/test_feature_spec.py::test_wrong_target PASSED                     [ 70%]
tests/test_feature_spec.py::test_target_used_as_feature PASSED           [ 70%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[casual] PASSED [ 71%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[registered] PASSED [ 71%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[instant] PASSED [ 72%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[yr] PASSED     [ 72%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[dteday] PASSED [ 73%]
tests/test_feature_spec.py::test_allowed_domain_incompatible PASSED      [ 74%]
tests/test_feature_spec.py::test_observed_domain_incompatible PASSED     [ 74%]
tests/test_feature_spec.py::test_storage_type_incompatible PASSED        [ 75%]
tests/test_feature_spec.py::test_incomplete_input_contract PASSED        [ 75%]
tests/test_feature_spec.py::test_feature_order_inconsistent PASSED       [ 76%]
tests/test_feature_spec.py::test_contract_observed_domain_incompatible PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[method-random] PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[shuffle-True] PASSED [ 78%]
tests/test_feature_spec.py::test_invalid_temporal_policy[group_by-None] PASSED [ 78%]
tests/test_feature_spec.py::test_invalid_temporal_policy[split_performed-True] PASSED [ 79%]
tests/test_feature_spec.py::test_invalid_temporal_policy[test_role-feature_selection] PASSED [ 80%]
tests/test_feature_spec.py::test_invalid_temporal_policy[target_eda_scope-full_dataset] PASSED [ 80%]
tests/test_feature_spec.py::test_invalid_temporal_policy[fix_before_target_eda-False] PASSED [ 81%]
tests/test_feature_spec.py::test_invalid_split_fractions PASSED          [ 81%]
tests/test_feature_spec.py::test_nonportable_path[C:\\member\\data.csv] PASSED [ 82%]
tests/test_feature_spec.py::test_nonportable_path[/home/member/data.csv] PASSED [ 82%]
tests/test_feature_spec.py::test_nonportable_path[\\\\server\\share\\data.csv] PASSED [ 83%]
tests/test_feature_spec.py::test_premature_parameters_rejected[mean_] PASSED [ 84%]
tests/test_feature_spec.py::test_premature_parameters_rejected[scaler_mean] PASSED [ 84%]
tests/test_feature_spec.py::test_premature_parameters_rejected[fitted_categories] PASSED [ 85%]
tests/test_feature_spec.py::test_premature_parameters_rejected[preprocessing_parameters] PASSED [ 85%]
tests/test_feature_spec.py::test_premature_parameters_rejected[coefficients] PASSED [ 86%]
tests/test_feature_spec.py::test_target_components_leakage_rule PASSED   [ 87%]
tests/test_feature_spec.py::test_preprocessing_must_fit_train_only PASSED [ 87%]
tests/test_feature_spec.py::test_unseen_category_not_claimed_learned PASSED [ 88%]
tests/test_feature_spec.py::test_date_context_separate PASSED            [ 88%]
tests/test_feature_spec.py::test_raw_and_processed_outputs_distinguished PASSED [ 89%]
tests/test_feature_spec.py::test_no_uncomputed_uncertainty_promised PASSED [ 90%]
tests/test_feature_spec.py::test_both_models_linear_in_coefficients PASSED [ 90%]
tests/test_feature_spec.py::test_v1_weather_codes_categorical PASSED     [ 91%]
tests/test_feature_spec.py::test_unknown_unit_may_remain_null PASSED     [ 91%]
tests/test_feature_spec.py::test_real_csv_header_mismatch PASSED         [ 92%]
tests/test_feature_spec.py::test_valid_strict_json PASSED                [ 92%]
tests/test_feature_spec.py::test_validation_preserves_configuration PASSED [ 93%]
tests/test_feature_spec.py::test_cli_failure_returns_nonzero PASSED      [ 94%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 94%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 95%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 95%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 96%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 97%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 97%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 98%]
tests/test_manim_environment.py::test_video_components PASSED            [ 98%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 99%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================ 170 passed in 12.28s =============================
```
