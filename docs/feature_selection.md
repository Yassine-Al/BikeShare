# Sélection des variables — spécification 1.4

## 1. Présentation du problème

Apprentissage supervisé de régression : estimer le nombre de locations réalisées pendant une heure, sous des conditions données. La demande potentielle et les demandes non satisfaites ne sont pas directement mesurées. L’algorithme principal futur est une régression linéaire multiple NumPy from scratch, optimisée par descente de gradient ; aucune implémentation à cette étape.

## 2. Définition de X et Y

`Y = cnt`, int64 dans la source, quantitative discrète, observée entre 1 et 977 (audit 1.2), domaine théorique entier non négatif, unité locations/heure. X contient sept variables sources ordonnées, pas nécessairement sept colonnes après encodage.
`BASELINE_FEATURES = ['season', 'hr', 'workingday', 'weathersit', 'temp', 'hum', 'windspeed']`
`CANDIDATE_FEATURES = ['mnth', 'holiday', 'weekday', 'atemp']`
`EXCLUDED_FEATURES = ['instant', 'yr', 'casual', 'registered']`
`CONTEXT_COLUMNS = ["dteday"]` ; la date reste dans les sources et le contexte.

## 3. Tableau de décision des 17 variables

| Variable | Décision | Justification |
| --- | --- | --- |
| instant | excluded_features | Identifiant séquentiel sans signification physique directe ; risque de proxy artificiel du temps. |
| dteday | context_columns | Contexte pour tri, identifiant temporel dteday+hr, séparation et documentation ; jamais date brute dans la matrice numérique. |
| season | baseline_features | Hypothèse de saisonnalité des locations ; codes catégoriels conservés, libellés empiriques non définitifs. |
| yr | excluded_features | Exclusion de conception : code limité à 2011/2012, sans convention arbitraire pour les années futures ; pas une fuite intrinsèque démontrée. |
| mnth | candidate_features | Candidate : saisonnalité mensuelle plus fine et cyclique ; redondance potentielle avec season, non mesurée. |
| hr | baseline_features | Hypothèse de variation horaire ; sept variables sources ne signifient pas sept colonnes après encodage. |
| holiday | candidate_features | Candidate : distinguer jours fériés et autres jours non ouvrables ; relation logique avec workingday. |
| weekday | candidate_features | Candidate : distinguer les jours ; cycle hebdomadaire, relation avec holiday et workingday. |
| workingday | baseline_features | Hypothèse de différence entre jours ouvrables et non ouvrables ; pas de pertinence statistique démontrée. |
| weathersit | baseline_features | Hypothèse d’effet des conditions météo ; codes catégoriels sans distance métrique imposée. |
| temp | baseline_features | Hypothèse d’effet thermique ; conserver la température normalisée, sans conversion Celsius non confirmée. |
| atemp | candidate_features | Candidate : température ressentie ; alternative possible à temp, redondance potentielle non mesurée. |
| hum | baseline_features | Hypothèse d’effet de l’humidité ; représentation source normalisée, échelle en pourcentage seulement documentaire. |
| windspeed | baseline_features | Hypothèse d’effet du vent ; conserver la valeur normalisée, unité physique inconnue. |
| casual | excluded_features | Composante directe de cnt : cnt=casual+registered, exclusion permanente anti-fuite. |
| registered | excluded_features | Composante directe de cnt : cnt=casual+registered, exclusion permanente anti-fuite. |
| cnt | target | Cible unique : nombre de locations effectivement réalisées durant une heure, pas demande non satisfaite. |

## 4. Sept features initiales

| Ordre | Nom | Type sémantique | Domaine autorisé | Pertinence théorique | Traitement envisagé |
| --- | --- | --- | --- | --- | --- |
| 1 | season | nominal_category | {"kind": "integer_category", "values": [1, 2, 3, 4]} | Hypothèse de saisonnalité des locations ; codes catégoriels conservés, libellés empiriques non définitifs. | V1 : encodage catégoriel avec référence cohérente et intercept ; aucun encodage exécuté. |
| 2 | hr | cyclic_category | {"kind": "integer_category", "values": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]} | Hypothèse de variation horaire ; sept variables sources ne signifient pas sept colonnes après encodage. | V1 : valeur numérique simple ; V2 : One-Hot ou alternative cyclique à comparer progressivement. |
| 3 | workingday | binary_category | {"kind": "integer_category", "values": [0, 1]} | Hypothèse de différence entre jours ouvrables et non ouvrables ; pas de pertinence statistique démontrée. | V1 : indicateur binaire conservé ; interaction hr × workingday à étudier en V2. |
| 4 | weathersit | ordinal_weather_category | {"kind": "integer_category", "values": [1, 2, 3, 4]} | Hypothèse d’effet des conditions météo ; codes catégoriels sans distance métrique imposée. | V1 : encodage catégoriel ; références et support des catégories à documenter sur entraînement. |
| 5 | temp | continuous_normalized | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | Hypothèse d’effet thermique ; conserver la température normalisée, sans conversion Celsius non confirmée. | Valeur normalisée source ; éventuelle standardisation supplémentaire apprise sur train uniquement. |
| 6 | hum | continuous_normalized | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | Hypothèse d’effet de l’humidité ; représentation source normalisée, échelle en pourcentage seulement documentaire. | Valeur normalisée source ; éventuelle standardisation train uniquement, pas de conversion d’entrée implicite. |
| 7 | windspeed | continuous_normalized | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | Hypothèse d’effet du vent ; conserver la valeur normalisée, unité physique inconnue. | Valeur normalisée source ; pas d’unité physique inventée ; éventuelle standardisation train uniquement. |
La pertinence est théorique et non démontrée par des corrélations ou performances. Elle devra être confirmée sur train/validation. Les calendriers peuvent être disponibles ex ante ; la météo dépend d’une observation, d’une prévision ou d’un scénario manuel explicitement identifié.

## 5. Quatre candidates

| Variable | Intérêt potentiel | Étude future |
| --- | --- | --- |
| mnth | Candidate : saisonnalité mensuelle plus fine et cyclique ; redondance potentielle avec season, non mesurée. | Étude cyclique/catégorielle en V2, comparée à season ; aucune combinaison redondante automatique. |
| holiday | Candidate : distinguer jours fériés et autres jours non ouvrables ; relation logique avec workingday. | Ajout contrôlé en V2 avec analyse de redondance logique, sans sélection sur test. |
| weekday | Candidate : distinguer les jours ; cycle hebdomadaire, relation avec holiday et workingday. | Étude cyclique/catégorielle en V2 ; pas d’écart numérique métrique imposé. |
| atemp | Candidate : température ressentie ; alternative possible à temp, redondance potentielle non mesurée. | Comparer temp seule, atemp seule ou combinaison justifiée sur train/validation ; aucune corrélation globale calculée. |
Les redondances sont des possibilités sémantiques, pas des corrélations fortes mesurées. Le jeu de test ne doit pas arbitrer les choix.

## 6. Exclusions et contexte

instant : index séquentiel, sans signification physique directe. yr : choix de conception lié au codage historique limité, et non fuite intrinsèque ; perte possible d’information de tendance annuelle. casual/registered : fuite directe confirmée. dteday : tri, identification, découpage et analyse temporelle futurs, jamais date brute dans X numérique.

## 7. Prévention du Data Leakage

La relation cnt=casual+registered est confirmée sur toutes les observations ; les deux composantes et leurs proxies sont interdites comme entrées. Tous les paramètres apprenables (moyennes, écarts-types, imputation éventuelle, catégories apprises, règles d’extrêmes et sélection statistique) seront ajustés sur train uniquement. Le même preprocessing et le même ordre encodé seront utilisés à l’entraînement et à la prédiction.
Pas de séparation aléatoire principale, ni d’observations futures utilisées pour le passé. day.csv reste une référence : les totaux réels du jour peuvent contenir des locations postérieures à l’heure prédite et sont interdits comme entrées. Ne pas choisir une feature par corrélation avec cnt sur toutes les données.
Météo observée, prévue et manuelle sont trois scénarios distincts. Une évaluation avec météo historiquement observée est conditionnelle à cette information ; elle ne mesure pas intégralement une chaîne opérationnelle de prévision météo.

## 8. V1 — Baseline

Même régression multiple from scratch NumPy et descente de gradient futures. hr numérique simple ; workingday binaire ; season/weathersit catégoriels ; météo normalisée source. Ne pas traiter season et weathersit comme des quantités continues. Une représentation affine de hr ne représente pas librement plusieurs pics ni le voisinage 23→0.
Une standardisation supplémentaire des entrées numériques pourra faciliter l’optimisation, avec ajustement train uniquement. Aucun calcul de moyenne, écart-type, encodage, coefficient ou hyperparamètre n’est effectué. Avec un intercept, prévoir une référence catégorielle cohérente pour éviter des dépendances exactes ; la matrice encodée reste à définir.

## 9. V2 — Optimized Linear Regression

Conserver le même algorithme, linéaire par rapport aux coefficients : y estimé = θ₀ + Σ θⱼ φⱼ(x). Les fonctions φ peuvent inclure des encodages ou interactions sans remplacer la régression par un autre algorithme.
Étudier progressivement One-Hot de hr, alternative cyclique, interaction hr × workingday, interactions météo justifiées, ajouts des candidates, temp contre atemp et encodage de mnth/weekday. Ne pas empiler automatiquement des représentations redondantes. Choisir sur train/validation ; gérer références catégorielles et intercept pour limiter les dépendances exactes.
Aucun Random Forest, XGBoost, réseau neuronal ou modèle complexe comme remplacement du modèle principal.

## 10. Protocole expérimental futur

Référence fixée avant l’EDA de la cible : environ 70 % des premières observations pour train, puis 15 % validation, puis 15 % test. Trier ultérieurement par dteday+hr et placer les frontières entre dates. Toutes les lignes existantes d’une date restent ensemble, y compris les jours incomplets de la source ; aucune exigence d’inventer 24 lignes. Les proportions exactes pourront varier légèrement.
Aucune frontière, date de coupure, liste d’indices ou taille de sous-ensemble calculée ici. Les contrôles structurels peuvent porter sur tout le dataset ; analyses de la cible et analyses guidant le modèle sur train ; validation pour les choix ; test réservé à l’évaluation finale. Deux années seulement : couvertures saisonnières et distributions peuvent différer entre blocs, sans garantie que chaque catégorie soit présente dans train.

## Calendrier méthodologique après la phase 1

Au début de la phase 2, fixer les frontières chronologiques avant toute EDA
statistique guidant le modèle, sans utiliser les valeurs de cnt. Viser environ
70 % / 15 % / 15 % des observations dans l'ordre temporel, en plaçant les
frontières entre dates : toutes les observations d'une date restent ensemble,
y compris celles d'une journée incomplète. Enregistrer les dates de coupure,
la règle de choix et l'identité des sources dans une configuration reproductible.
Aucune frontière ni partition n'est calculée pendant l'étape 1.5.

Les contrôles structurels et documentaires peuvent utiliser toutes les lignes.
Les analyses de la demande, corrélations et relations guidant le feature engineering
seront limitées à train. Consulter les observations futures pendant cette EDA
pour choisir les variables constitue une fuite indirecte, même si aucun scaler
n'a encore été ajusté. La validation servira aux comparaisons expérimentales ;
le test restera réservé à l'évaluation finale, sans sélection statistique sur lui.
Le découpage physique des fichiers et le preprocessing auront lieu en phase 3.
Le même preprocessing ajusté sur train sera ensuite réutilisé en prédiction.

Cette précision organise les phases futures et conserve la politique 70/15/15
déjà spécifiée dans `config/feature_spec.json`. Aucun choix V1/V2 n'est démontré
par des résultats à ce stade. Les références catégorielles, interactions,
standardisation, ajouts des candidates et post-traitement restent à valider.

## 11. Catégories rares

weathersit=4 apparaît trois fois dans la source. Risques : faible support, estimation instable, absence possible de train et généralisation non démontrée. Aucune fusion, suppression ou pondération produite.
Politique spécifiée pour le futur : entrée manquante, hors domaine ou catégorie inconnue → refus ; catégorie connue mais absente de train → refus avec avertissement tant qu’une autre politique n’a pas été validée. Une catégorie rare présente dans train peut être acceptée avec avertissement de support faible, sans garantie de bonne estimation. Ne jamais assimiler silencieusement une catégorie non apprise à la référence.

## 12. Limites et décisions à confirmer

Codes season 1–4 préservés, interprétation documentaire maintenue ; températures et vent normalisés, sans conversion physique arbitraire ; humidité normalisée pour le modèle. Timestamps naïfs, sans DST/fuseau inventé. Les heures absentes ne sont pas zéro location ; conserver les lignes existantes.
À décider sur les phases autorisées : encodages et références, standardisation, ajouts des candidates, horizon météo, politique alternative de catégories non apprises, arrondi et limitation non négative. Les métriques brutes et post-traitées devront être distinctes. Aucun chiffre de performance ni paramètre appris n’est enregistré.

## Références et état

Sources locales conservées : [dictionnaire](data_dictionary.md), [conventions](data_conventions.md), [audit 1.2](../reports/data_quality_report.md). Configuration exploitable : [feature_spec.json](../config/feature_spec.json). Contrat détaillé : [prediction_contract.md](prediction_contract.md).
Les groupes sont des décisions spécifiées à l’étape 1.4 ; l’efficacité statistique et les choix V2 restent des hypothèses expérimentales. Aucune EDA, sélection statistique, transformation, séparation ou prédiction réalisée.

## Validation réelle de l’étape 1.4

Statut : **PASS**, 16 décembre 2026 (Africa/Casablanca). Validateur exécuté depuis la racine et depuis `.venv`, code 0 dans les deux cas.

```powershell
.\.venv\Scripts\python.exe scripts/validate_feature_spec.py
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.step14-validation/full-tmp -o cache_dir=.venv/.step14-validation/full-cache
.\.venv\Scripts\python.exe -m pip check
```

Les répertoires temporaires désignent le contrôle effectué ; choisir un dossier dédié neuf pour une prochaine exécution. Aucun test désactivé. Les 48 nouveaux tests utilisent des configurations fictives et des métadonnées synthétiques, sans lire les observations UCI.

Sortie complète de pytest, chemin personnel de racine remplacé par `.` :

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.step14-validation\full-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 153 items

tests/test_data_dictionary.py::test_seventeen_unique_ordered_variables PASSED [  0%]
tests/test_data_dictionary.py::test_duplicate_names_detected PASSED      [  1%]
tests/test_data_dictionary.py::test_header_order_mismatch PASSED         [  1%]
tests/test_data_dictionary.py::test_missing_variable PASSED              [  2%]
tests/test_data_dictionary.py::test_missing_required_field PASSED        [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-inconnu-s\xe9mantique] PASSED [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-continuous_normalized-s\xe9mantique] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[category-unknown-cat\xe9gorie] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[documentation_status-MAYBE-statut] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[distinct_count-999-cardinalit\xe9] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[storage_type-float64-stockage] PASSED [  7%]
tests/test_data_dictionary.py::test_invalid_contract_fields[sources-value6-source] PASSED [  7%]
tests/test_data_dictionary.py::test_observed_domain_mismatch PASSED      [  8%]
tests/test_data_dictionary.py::test_categorical_codes_incomplete PASSED  [  9%]
tests/test_data_dictionary.py::test_nonexistent_example PASSED           [  9%]
tests/test_data_dictionary.py::test_example_must_match_its_record PASSED [ 10%]
tests/test_data_dictionary.py::test_target_identification PASSED         [ 11%]
tests/test_data_dictionary.py::test_direct_leakage_components[casual] PASSED [ 11%]
tests/test_data_dictionary.py::test_direct_leakage_components[registered] PASSED [ 12%]
tests/test_data_dictionary.py::test_valid_strict_json PASSED             [ 13%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[NaN] PASSED [ 13%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[Infinity] PASSED [ 14%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[-Infinity] PASSED [ 15%]
tests/test_data_dictionary.py::test_duplicate_json_keys_rejected PASSED  [ 15%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[C:\\private\\source.csv] PASSED [ 16%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[/home/member/source.csv] PASSED [ 16%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[\\\\server\\share\\source.csv] PASSED [ 17%]
tests/test_data_dictionary.py::test_unknown_information_can_remain_null PASSED [ 18%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[season] PASSED [ 18%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[temp] PASSED [ 19%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[atemp] PASSED [ 20%]
tests/test_data_dictionary.py::test_unresolved_without_precaution_rejected PASSED [ 20%]
tests/test_data_dictionary.py::test_validation_preserves_inputs PASSED   [ 21%]
tests/test_data_dictionary.py::test_cli_returns_nonzero_on_invalid_dictionary PASSED [ 22%]
tests/test_data_inspection.py::test_conforming_dataset PASSED            [ 22%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [ 23%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [ 24%]
tests/test_data_inspection.py::test_missing_value PASSED                 [ 24%]
tests/test_data_inspection.py::test_infinite_value PASSED                [ 25%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [ 26%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [ 26%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 27%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 28%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 28%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 29%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 30%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 30%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 31%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 32%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 32%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 33%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 33%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 34%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 35%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 35%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 36%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 37%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 37%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 38%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 39%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 39%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 40%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 41%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 41%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 42%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 43%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 43%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 44%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 45%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 45%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 46%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 47%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 47%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 48%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 49%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 49%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 50%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 50%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 51%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 52%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 52%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 53%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 54%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 54%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 55%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 57%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 58%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 59%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 60%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 60%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 61%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 62%]
tests/test_feature_spec.py::test_conforming_configuration PASSED         [ 62%]
tests/test_feature_spec.py::test_missing_required_field PASSED           [ 63%]
tests/test_feature_spec.py::test_missing_required_variable PASSED        [ 64%]
tests/test_feature_spec.py::test_unknown_feature PASSED                  [ 64%]
tests/test_feature_spec.py::test_duplicate_feature PASSED                [ 65%]
tests/test_feature_spec.py::test_overlap_between_groups PASSED           [ 66%]
tests/test_feature_spec.py::test_wrong_target PASSED                     [ 66%]
tests/test_feature_spec.py::test_target_used_as_feature PASSED           [ 67%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[casual] PASSED [ 67%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[registered] PASSED [ 68%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[instant] PASSED [ 69%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[yr] PASSED     [ 69%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[dteday] PASSED [ 70%]
tests/test_feature_spec.py::test_allowed_domain_incompatible PASSED      [ 71%]
tests/test_feature_spec.py::test_observed_domain_incompatible PASSED     [ 71%]
tests/test_feature_spec.py::test_storage_type_incompatible PASSED        [ 72%]
tests/test_feature_spec.py::test_incomplete_input_contract PASSED        [ 73%]
tests/test_feature_spec.py::test_feature_order_inconsistent PASSED       [ 73%]
tests/test_feature_spec.py::test_contract_observed_domain_incompatible PASSED [ 74%]
tests/test_feature_spec.py::test_invalid_temporal_policy[method-random] PASSED [ 75%]
tests/test_feature_spec.py::test_invalid_temporal_policy[shuffle-True] PASSED [ 75%]
tests/test_feature_spec.py::test_invalid_temporal_policy[group_by-None] PASSED [ 76%]
tests/test_feature_spec.py::test_invalid_temporal_policy[split_performed-True] PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[test_role-feature_selection] PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[target_eda_scope-full_dataset] PASSED [ 78%]
tests/test_feature_spec.py::test_invalid_temporal_policy[fix_before_target_eda-False] PASSED [ 79%]
tests/test_feature_spec.py::test_invalid_split_fractions PASSED          [ 79%]
tests/test_feature_spec.py::test_nonportable_path[C:\\member\\data.csv] PASSED [ 80%]
tests/test_feature_spec.py::test_nonportable_path[/home/member/data.csv] PASSED [ 81%]
tests/test_feature_spec.py::test_nonportable_path[\\\\server\\share\\data.csv] PASSED [ 81%]
tests/test_feature_spec.py::test_premature_parameters_rejected[mean_] PASSED [ 82%]
tests/test_feature_spec.py::test_premature_parameters_rejected[scaler_mean] PASSED [ 83%]
tests/test_feature_spec.py::test_premature_parameters_rejected[fitted_categories] PASSED [ 83%]
tests/test_feature_spec.py::test_premature_parameters_rejected[preprocessing_parameters] PASSED [ 84%]
tests/test_feature_spec.py::test_premature_parameters_rejected[coefficients] PASSED [ 84%]
tests/test_feature_spec.py::test_target_components_leakage_rule PASSED   [ 85%]
tests/test_feature_spec.py::test_preprocessing_must_fit_train_only PASSED [ 86%]
tests/test_feature_spec.py::test_unseen_category_not_claimed_learned PASSED [ 86%]
tests/test_feature_spec.py::test_date_context_separate PASSED            [ 87%]
tests/test_feature_spec.py::test_raw_and_processed_outputs_distinguished PASSED [ 88%]
tests/test_feature_spec.py::test_no_uncomputed_uncertainty_promised PASSED [ 88%]
tests/test_feature_spec.py::test_both_models_linear_in_coefficients PASSED [ 89%]
tests/test_feature_spec.py::test_v1_weather_codes_categorical PASSED     [ 90%]
tests/test_feature_spec.py::test_unknown_unit_may_remain_null PASSED     [ 90%]
tests/test_feature_spec.py::test_real_csv_header_mismatch PASSED         [ 91%]
tests/test_feature_spec.py::test_valid_strict_json PASSED                [ 92%]
tests/test_feature_spec.py::test_validation_preserves_configuration PASSED [ 92%]
tests/test_feature_spec.py::test_cli_failure_returns_nonzero PASSED      [ 93%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 94%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 94%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 95%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 96%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 96%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 97%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 98%]
tests/test_manim_environment.py::test_video_components PASSED            [ 98%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 99%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================= 153 passed in 6.08s =============================
```

Sortie de pip check :

```text
No broken requirements found.
```

Les cinq sources sont identiques octet par octet à l’état initial. Rapports, dictionnaires, anciennes sources et tests, requirements et 146 versions applicatives sont conservés. Aucun fichier indexé, commit ou dépôt distant. Aucun preprocessing, découpage, sélection statistique, modèle ou donnée traitée.
