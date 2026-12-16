# Clôture de la phase 1 — validation 1.5

## A. Résumé exécutif

**Phase 1 : PASS. Étape 1.5 : PASS.** Audit UTC : 2026-12-16T01:13:08.038814+00:00.
Date locale : 16 décembre 2026, Africa/Casablanca. Qualité : **utilisable avec réserves**.
Les données, dictionnaire, conventions, features et contrat sont cohérents.
Les quatre étudiants disposent d'un point d'entrée hors ligne et de preuves
reproductibles. Aucun algorithme de prédiction ni résultat expérimental produit.

## B. Intégrité et provenance

UCI Bike Sharing 275, DOI 10.24432/C5W894 ; Hadi Fanaee-T et João Gama ; CC BY 4.0.
Les mentions d'attribution et liens de licence sont présents dans les métadonnées
et docs/dataset.md. Provenance et licence relues localement, sans nouvelle requête réseau.
hour.csv : **17 379 × 17** ; day.csv : **731 × 16**. En-têtes et ordre conformes.
Les cinq empreintes sont identiques aux références immuables de 1.1 ; CRC PASS,
trois fichiers extraits identiques à l'archive, protection Git -text confirmée.

| Fichier | Octets | SHA-256 réellement recalculé | Statut |
| --- | --- | --- | --- |
| bike-sharing-dataset.zip | 279992 | `b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401` | PASS |
| hour.csv | 1156736 | `e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f` | PASS |
| day.csv | 57569 | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` | PASS |
| Readme.txt | 5607 | `b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175` | PASS |
| dataset_metadata.json | 3251 | `bc93dfb69b3df4159bc057baaa59d041fafc6ce50448b73c78b832a480f6ee25` | PASS |

## C. Qualité réellement recalculée

Réutilisation de src/data_inspection.py : comparaison de toutes les sections
stables du rapport, y compris types, domaines, caractères, valeurs manquantes,
doublons, relations, couverture, premières/dernières lignes et constats.
Seules la date courante et les anciennes métadonnées d'exécution sont exclues
de la comparaison. Aucun rapport 1.2 réécrit.

- Zéro cellule manquante, doublon, valeur hors domaine ou infinie dans les deux CSV.
- 17 544 créneaux naïfs ; 17 379 observations ; **165 absences**, comparées une à une
  avec timestamp/date/heure dans reports/missing_hours.csv.
- **655 journées complètes, 76 incomplètes** ; 731 dates, ordre chronologique,
  période 2011–2012 et 29 février 2012 confirmés.
- cnt=casual+registered et workingday : **100 %** dans les deux fichiers.
- Les trois compteurs horaires totalisent exactement day.csv sur **731 dates**.
- **4 WARNING, 2 INFO, 0 ERROR, 0 CRITICAL**, inchangés. Absence horaire ≠ zéro location.

## D. Dictionnaire et conventions

Les 17 fiches et leur ordre, domaines, types informatiques/sémantiques, unités,
exemples, catégories, risques de fuite et preuves sont validés. Les tables du
dictionnaire Markdown sont comparées au JSON ; le JSON est comparé au CSV réel
et au rapport recalculé. Relecture des conventions et précautions complétée.
Dimanche=0/samedi=6 et année 0=2011/1=2012 sont cohérents avec les dates ;
holiday/workingday restent binaires dans le contexte historique de Washington D.C.

Les codes saisonniers 1–4 sont conservés. Hiver/printemps/été/automne reste une
interprétation empirique, sans effacer le Readme contradictoire. temp et atemp
restent normalisées, sans conversion Celsius certaine ; hum×100 est documenté
comme pourcentage. Le vent reste normalisé, sans unité physique confirmée.
Fuseau inconnu, aucune correction DST ni imputation arbitraire. Trois observations
weathersit=4 seulement, sans suppression ni performance présumée.

## E. Features et contrat

- **X initial ordonné** : season, hr, workingday, weathersit, temp, hum, windspeed.
- **Candidates** : mnth, holiday, weekday, atemp.
- **Exclues** : instant, yr, casual, registered.
- **Contexte** : dteday. **Cible Y** : cnt.

Les 17 variables sont couvertes une fois, sans recouvrement. yr est exclue par
conception, avec une perte possible de tendance annuelle, pas pour fuite intrinsèque.
Contrat de sept entrées requises typées, normalisées et finies ; refus des valeurs
manquantes, hors domaine ou catégories inconnues. Support catégoriel appris sur
train à vérifier plus tard ; sorties brutes et éventuels arrondis/limitation
non négative distingués. Modes météo observée/prévue/scénario manuel explicites.
Tables JSON et Markdown du contrat concordantes ; aucun moteur implémenté.

## F. Prévention des fuites et stratégies

1. casual/registered et leurs proxies exclus.
2. Totaux journaliers réalisés interdits comme entrées horaires.
3. Séparation chronologique, dates entières, sans mélange aléatoire.
4. Transformations apprenables et règles statistiques ajustées sur train uniquement.
5. Validation réservée aux choix expérimentaux.
6. Test réservé à l'évaluation finale.
7. Même preprocessing et ordre des entrées à l'entraînement et en prédiction.
8. Météo observée, prévision et scénario distingués ; évaluation historique conditionnelle.
9. Aucune sélection statistique fondée sur le test.

V1 et V2 utiliseront une régression multiple NumPy from scratch optimisée par
descente de gradient, linéaire en coefficients. V1 : hr numérique, season et weathersit
catégoriels, workingday binaire, météo numérique normalisée. V2 : encodages horaires,
interaction hr×workingday, candidates, standardisation et redondances à étudier
progressivement. Aucun bénéfice statistique ni performance démontré.

## G. Méthodologie prévue pour la phase 2

Au début de la phase 2, après autorisation, fixer sans cnt les frontières
chronologiques environ 70/15/15, entre dates entières, puis consigner une
configuration reproductible avant toute EDA guidant le modèle. Aucune frontière
n'est calculée à l'étape 1.5. Les contrôles structurels/documentaires restent
autorisés sur tout le dataset. Les analyses de demande, corrélations et relations
guidant le feature engineering seront limitées à train : utiliser le futur pour
ces choix introduirait une fuite indirecte. Validation pour les comparaisons,
test pour l'évaluation finale. **Découpage physique et preprocessing : phase 3.**

## H. Commandes et validation globale

Préfixe `.\.venv\Scripts\python.exe` utilisé explicitement. MiKTeX ajouté au
PATH du processus de tests seulement ; aucune configuration persistante modifiée.
Les tests MiKTeX ont nécessité l'accès aux exécutables existants hors bac à sable,
sans élévation Windows administrateur ni installation. Le validateur global ne
lance pas implicitement pytest, pip check ou Git ; ces preuves sont collectées séparément.

| Contrôle | Commande exécutée | Code | Statut |
| --- | --- | --- | --- |
| dictionary | `.\.venv\Scripts\python.exe scripts/validate_data_dictionary.py` | 0 | PASS |
| features | `.\.venv\Scripts\python.exe scripts/validate_feature_spec.py` | 0 | PASS |
| global_root | `.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py` | 0 | PASS |
| global_other_cwd | `.\.venv\Scripts\python.exe .\scripts\validate_dataset_phase.py` | 0 | PASS |
| pytest | `.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.step15-validation/final-tmp -o cache_dir=.venv/.step15-validation/final-cache` | 0 | PASS |
| pip_check | `.\.venv\Scripts\python.exe -m pip check` | 0 | PASS |

Le répertoire alternatif est un dossier temporaire isolé sous .venv ; le script
trouve toujours la racine via son emplacement. Les quatre commandes de validation
fonctionnent hors ligne. Option --report : nouveau fichier strict uniquement,
jamais écrasement d'une entrée. Les tests vérifient aussi les anomalies injectées
dans des copies temporaires, sans toucher les sources originales.
Dans les commandes assainies du tableau, `.` représente la racine du projet,
même lorsque le répertoire courant diffère ; les chemins absolus effectivement
passés au sous-processus ont été remplacés pour éviter un chemin personnel.
Contrôles CLI supplémentaires exécutés : `--report` depuis le répertoire alternatif
produit un nouveau JSON strict avec code 0 ; une invocation du point d'entrée
sur un projet temporaire vide retourne bien **1** avec statut BLOCKED et fichiers
obligatoires signalés. Les entrées restent inchangées dans les deux cas.

| Vérification globale | Résultat |
| --- | --- |
| livrables | PASS |
| sources_et_acquisition_1_1 | PASS |
| qualite_recalculee_1_2 | PASS |
| dictionnaire_1_3 | PASS |
| features_contrat_anti_fuite_1_4 | PASS |
| coherence_documentaire | PASS |
| conventions_et_qualite_dictionnaire | PASS |
| architecture_et_perimetre | PASS |
| preservation_des_entrees | PASS |

## I. Tests et dépendances

**162 passed in 12.04s**, dont **153 anciens + 9 nouveaux**, zéro échec/skip/xfail.
Les six fichiers de tests précédents sont inchangés ; aucun test désactivé.
Les tests d'intégration couvrent livrables cohérents, absence de fichier, hash
incorrect, contradiction dictionnaire/spec, feature interdite, séparation incohérente,
JSON strict, distinction WARNING/erreur et préservation des entrées.

12 dépendances directes, 146 versions applicatives verrouillées conservées ;
147 distributions avec pip 26.2.1. Toutes les distributions proviennent du
site-packages de .venv et concordent avec l'inventaire antérieur. Requirements
et verrou inchangés ; aucune installation, suppression ou mise à jour.

Sortie complète de pip check :

```text
No broken requirements found.
```

Sortie complète du dernier pytest, racine personnelle remplacée par `.`
(les chemins fictifs des tests de portabilité restent des entrées synthétiques) :

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.step15-validation\final-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 162 items

tests/test_data_dictionary.py::test_seventeen_unique_ordered_variables PASSED [  0%]
tests/test_data_dictionary.py::test_duplicate_names_detected PASSED      [  1%]
tests/test_data_dictionary.py::test_header_order_mismatch PASSED         [  1%]
tests/test_data_dictionary.py::test_missing_variable PASSED              [  2%]
tests/test_data_dictionary.py::test_missing_required_field PASSED        [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-inconnu-s\xe9mantique] PASSED [  3%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-continuous_normalized-s\xe9mantique] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[category-unknown-cat\xe9gorie] PASSED [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[documentation_status-MAYBE-statut] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[distinct_count-999-cardinalit\xe9] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[storage_type-float64-stockage] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[sources-value6-source] PASSED [  7%]
tests/test_data_dictionary.py::test_observed_domain_mismatch PASSED      [  8%]
tests/test_data_dictionary.py::test_categorical_codes_incomplete PASSED  [  8%]
tests/test_data_dictionary.py::test_nonexistent_example PASSED           [  9%]
tests/test_data_dictionary.py::test_example_must_match_its_record PASSED [  9%]
tests/test_data_dictionary.py::test_target_identification PASSED         [ 10%]
tests/test_data_dictionary.py::test_direct_leakage_components[casual] PASSED [ 11%]
tests/test_data_dictionary.py::test_direct_leakage_components[registered] PASSED [ 11%]
tests/test_data_dictionary.py::test_valid_strict_json PASSED             [ 12%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[NaN] PASSED [ 12%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[Infinity] PASSED [ 13%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[-Infinity] PASSED [ 14%]
tests/test_data_dictionary.py::test_duplicate_json_keys_rejected PASSED  [ 14%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[C:\\private\\source.csv] PASSED [ 15%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[/home/member/source.csv] PASSED [ 16%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[\\\\server\\share\\source.csv] PASSED [ 16%]
tests/test_data_dictionary.py::test_unknown_information_can_remain_null PASSED [ 17%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[season] PASSED [ 17%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[temp] PASSED [ 18%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[atemp] PASSED [ 19%]
tests/test_data_dictionary.py::test_unresolved_without_precaution_rejected PASSED [ 19%]
tests/test_data_dictionary.py::test_validation_preserves_inputs PASSED   [ 20%]
tests/test_data_dictionary.py::test_cli_returns_nonzero_on_invalid_dictionary PASSED [ 20%]
tests/test_data_inspection.py::test_conforming_dataset PASSED            [ 21%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [ 22%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [ 22%]
tests/test_data_inspection.py::test_missing_value PASSED                 [ 23%]
tests/test_data_inspection.py::test_infinite_value PASSED                [ 24%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [ 24%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [ 25%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 25%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 26%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 27%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 27%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 28%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 29%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 29%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 30%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 30%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 31%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 32%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 32%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 33%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 33%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 34%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 35%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 35%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 36%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 37%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 37%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 38%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 38%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 39%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 40%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 40%]
tests/test_dataset_phase_validation.py::test_coherent_deliverables PASSED [ 41%]
tests/test_dataset_phase_validation.py::test_missing_required_file PASSED [ 41%]
tests/test_dataset_phase_validation.py::test_metadata_hash_pinned_independently PASSED [ 42%]
tests/test_dataset_phase_validation.py::test_dictionary_specification_contradiction PASSED [ 43%]
tests/test_dataset_phase_validation.py::test_forbidden_feature PASSED    [ 43%]
tests/test_dataset_phase_validation.py::test_incoherent_split_policy PASSED [ 44%]
tests/test_dataset_phase_validation.py::test_strict_json_report_without_overwriting_sources PASSED [ 45%]
tests/test_dataset_phase_validation.py::test_documented_warning_vs_mandatory_failure PASSED [ 45%]
tests/test_dataset_phase_validation.py::test_all_inputs_preserved PASSED [ 46%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 46%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 47%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 48%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 48%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 49%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 50%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 50%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 51%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 51%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 52%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 53%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 53%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 54%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 54%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 55%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 56%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 57%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 59%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 59%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 60%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 61%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 61%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 62%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 62%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 63%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 64%]
tests/test_feature_spec.py::test_conforming_configuration PASSED         [ 64%]
tests/test_feature_spec.py::test_missing_required_field PASSED           [ 65%]
tests/test_feature_spec.py::test_missing_required_variable PASSED        [ 66%]
tests/test_feature_spec.py::test_unknown_feature PASSED                  [ 66%]
tests/test_feature_spec.py::test_duplicate_feature PASSED                [ 67%]
tests/test_feature_spec.py::test_overlap_between_groups PASSED           [ 67%]
tests/test_feature_spec.py::test_wrong_target PASSED                     [ 68%]
tests/test_feature_spec.py::test_target_used_as_feature PASSED           [ 69%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[casual] PASSED [ 69%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[registered] PASSED [ 70%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[instant] PASSED [ 70%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[yr] PASSED     [ 71%]
tests/test_feature_spec.py::test_forbidden_numeric_inputs[dteday] PASSED [ 72%]
tests/test_feature_spec.py::test_allowed_domain_incompatible PASSED      [ 72%]
tests/test_feature_spec.py::test_observed_domain_incompatible PASSED     [ 73%]
tests/test_feature_spec.py::test_storage_type_incompatible PASSED        [ 74%]
tests/test_feature_spec.py::test_incomplete_input_contract PASSED        [ 74%]
tests/test_feature_spec.py::test_feature_order_inconsistent PASSED       [ 75%]
tests/test_feature_spec.py::test_contract_observed_domain_incompatible PASSED [ 75%]
tests/test_feature_spec.py::test_invalid_temporal_policy[method-random] PASSED [ 76%]
tests/test_feature_spec.py::test_invalid_temporal_policy[shuffle-True] PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[group_by-None] PASSED [ 77%]
tests/test_feature_spec.py::test_invalid_temporal_policy[split_performed-True] PASSED [ 78%]
tests/test_feature_spec.py::test_invalid_temporal_policy[test_role-feature_selection] PASSED [ 79%]
tests/test_feature_spec.py::test_invalid_temporal_policy[target_eda_scope-full_dataset] PASSED [ 79%]
tests/test_feature_spec.py::test_invalid_temporal_policy[fix_before_target_eda-False] PASSED [ 80%]
tests/test_feature_spec.py::test_invalid_split_fractions PASSED          [ 80%]
tests/test_feature_spec.py::test_nonportable_path[C:\\member\\data.csv] PASSED [ 81%]
tests/test_feature_spec.py::test_nonportable_path[/home/member/data.csv] PASSED [ 82%]
tests/test_feature_spec.py::test_nonportable_path[\\\\server\\share\\data.csv] PASSED [ 82%]
tests/test_feature_spec.py::test_premature_parameters_rejected[mean_] PASSED [ 83%]
tests/test_feature_spec.py::test_premature_parameters_rejected[scaler_mean] PASSED [ 83%]
tests/test_feature_spec.py::test_premature_parameters_rejected[fitted_categories] PASSED [ 84%]
tests/test_feature_spec.py::test_premature_parameters_rejected[preprocessing_parameters] PASSED [ 85%]
tests/test_feature_spec.py::test_premature_parameters_rejected[coefficients] PASSED [ 85%]
tests/test_feature_spec.py::test_target_components_leakage_rule PASSED   [ 86%]
tests/test_feature_spec.py::test_preprocessing_must_fit_train_only PASSED [ 87%]
tests/test_feature_spec.py::test_unseen_category_not_claimed_learned PASSED [ 87%]
tests/test_feature_spec.py::test_date_context_separate PASSED            [ 88%]
tests/test_feature_spec.py::test_raw_and_processed_outputs_distinguished PASSED [ 88%]
tests/test_feature_spec.py::test_no_uncomputed_uncertainty_promised PASSED [ 89%]
tests/test_feature_spec.py::test_both_models_linear_in_coefficients PASSED [ 90%]
tests/test_feature_spec.py::test_v1_weather_codes_categorical PASSED     [ 90%]
tests/test_feature_spec.py::test_unknown_unit_may_remain_null PASSED     [ 91%]
tests/test_feature_spec.py::test_real_csv_header_mismatch PASSED         [ 91%]
tests/test_feature_spec.py::test_valid_strict_json PASSED                [ 92%]
tests/test_feature_spec.py::test_validation_preserves_configuration PASSED [ 93%]
tests/test_feature_spec.py::test_cli_failure_returns_nonzero PASSED      [ 93%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 94%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 95%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 95%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 96%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 96%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 97%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 98%]
tests/test_manim_environment.py::test_video_components PASSED            [ 98%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 99%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================ 162 passed in 12.04s =============================
```

## J. Fichiers et audit Git/périmètre

Créés : scripts/validate_dataset_phase.py (audit), tests/test_dataset_phase_validation.py
(9 tests d'intégration), reports/phase_1_validation.json (preuves structurées),
reports/phase_1_validation.md (présente synthèse).
Modifiés : AGENTS.md (périmètre seul), README.md, docs/dataset.md,
docs/quickstart.md (état et procédures), docs/feature_selection.md (calendrier futur).
Les décisions de config/feature_spec.json restent inchangées.

**52 fichiers protégés inchangés en SHA-256**, comprenant sources brutes, dictionnaires,
anciens rapports/tests et dépendances. Les 21 règles sont conservées en octets.
Git : racine correcte, **0 commit, aucun remote, index vide**. Quatre sources brutes
-text ; .venv/caches/médias/secrets/temporaires ignorés. Les quatre nouveaux fichiers
sont suivables. Les 13 .gitkeep initiaux sont conservés. Configurations portables
sans chemin personnel ; aucun secret détecté par les motifs usuels vérifiés,
sans prétention d'audit exhaustif de sécurité.
data/processed, notebooks, models, application, reports/figures : aucun développement
prématuré ; pas de partition, preprocessing, EDA ou animation académique définitive.

## K. Limites et difficultés

Pas d'erreur de données ni de test à corriger. L'environnement de terminal hérite
d'un ancien PATH ; le chemin MiKTeX existant a été ajouté temporairement comme
documenté. Les réserves historiques sont conservées, pas maquillées en PASS qualité.
La normalisation thermique, l'unité du vent, le fuseau/DST, les 165 lacunes,
la rareté météo et le caractère local/historique limitent l'interprétation.
Le calendrier DCHR indépendant et les publications n'ont pas été reconsultés
pendant cet audit hors ligne ; aucune reproduction sur autre ordinateur ni
généralisation opérationnelle testée. Encodages/références, candidates,
standardisation, horizon météo, catégories absentes de train, arrondi et limitation
non négative restent à confirmer dans les phases autorisées. Aucun rendu Manim
supplémentaire nécessaire à cet audit dataset ; tests de composants réexécutés.
Nettoyage des seuls temporaires de cette étape : **PASS**, dossier
`.venv/.step15-validation` supprimé après vérification des chemins et absence de
redirection. Les 52 empreintes protégées et les règles permanentes sont de nouveau
vérifiées après nettoyage. Aucun serveur ni kernel démarré à l'étape 1.5 ; tous
les sous-processus de validation ont terminé. Détails horodatés dans le JSON.

## L. Validation des étapes

| Étape | Statut technique | Preuves |
| --- | --- | --- |
| 1.1 | PASS | Empreintes fixes, métadonnées, CRC et octets ; acquisition historique relue, aucun nouveau téléchargement. |
| 1.2 | PASS | Recalcul complet en mémoire identique au rapport 1.2 ; liste exacte des 165 absences identique. |
| 1.3 | PASS | Validateur exécuté ; 17 fiches, tableaux Markdown et conventions cohérents. |
| 1.4 | PASS | Validateur exécuté ; groupes, domaines, contrats et protocole conformes ; configuration inchangée. |
| 1.5 | PASS | Audit hors ligne depuis deux répertoires ; 162 tests ; pip check ; audit Git et intégrité. |

## M. Conclusion et arrêt

- Étape 1.5 : **PASS**.
- Phase 1 : **PASS**, terminée.
- Qualité : **utilisable avec réserves**.
- Préparation technique pour la phase 2 : **PASS**.
- Autorisation de commencer la phase 2 : **en attente de validation de l'utilisateur**.

Arrêt après cette clôture : aucune EDA ou autre phase commencée.
