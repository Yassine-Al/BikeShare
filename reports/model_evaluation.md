# Phases 6 et 7 — entraînement, sélection et évaluation BikeShare

Statut des calculs : **PASS**. Audit final et nettoyage : voir [model_validation.json](model_validation.json).
Date UTC : 2026-12-16T13:45:54.263624+00:00. Toutes les métriques sont réellement mesurées.

## A. Protocole et architecture

Régression principale LinearRegressionScratch NumPy, algorithme inchangé : batch,
poids/biais initiaux nuls, MSE sans facteur 1/2, gradients avec facteur 2 et mises
à jour simultanées. Métriques NumPy, vérifiées contre sklearn.metrics. R² constant
mathématiquement indéfini : null dans un bilan, erreur explicite dans r2_score.
Entrées réelles : 12 163 train, 2 616 validation, 2 600 test, frontières fixes.
SHA-256, types float64/int64, dimensions, ordre, timestamps et correspondance
exacte au preprocessing sauvegardé vérifiés. CSV lu avec nrows limité avant test.

## B. Taux et conditionnement train uniquement

H=(2/m) Z.T@Z ; L=max(eig(H)). Trois essais par version : 0,5/L, 1/L, 1,5/L.
Budget : 30 000 mises à jour par essai, tolérance ||[dw,db]||₂ <= 0,001.
Hessiennes de rang complet : 12/12 et 57/57 ; conditionnements respectifs
7313.63 et
7964.13.
Le rang complet ne supprime pas les directions lentes des catégories rares.
Un thread BLAS ; durées propres à cette machine, hors chargement.

## C. Convergence et budget

| Modèle | alpha=1,5/L | Mises à jour | Coût initial → final | Norme finale | Durée (s) | Arrêt |
| --- | --- | --- | --- | --- | --- | --- |
| V1 | 0.416720417012 | 15486 | 48863.345 → 15179.166486 | 0.000999991471 | 1.405 | gradient_tolerance |
| V2 | 0.403324183217 | 17573 | 48863.345 → 5403.782367 | 0.000999954375 | 4.420 | gradient_tolerance |

Les deux modèles retenus atteignent le seuil gradient_tolerance : convergence
**au seuil documenté**, sans prétendre à une solution exacte. Les essais 0,5/L
atteignent max_iterations, avec normes finales 0,00308147 et 0,00446384 : ils ne
sont pas déclarés convergés. Choix du taux parmi les essais convergés : nombre
minimal d'itérations, sans métrique validation. Six fits NumPy au total ; aucune
recherche supplémentaire sur test. Historique complet dans training_summary.json ;
le dernier coût correspond exactement aux paramètres conservés.

## D. Comparaison train et validation — sortie brute

| Modèle | Partition | Features | MAE | MSE | RMSE | R² |
| --- | --- | --- | --- | --- | --- | --- |
| Mean Baseline | train | 0 | 119.752607 | 23281.810859 | 152.583783 | 0.000000 |
| Mean Baseline | validation | 0 | 194.497802 | 64891.020653 | 254.737160 | -0.295180 |
| V1 | train | 11 | 90.791636 | 15179.166486 | 123.203760 | 0.348025 |
| V1 | validation | 11 | 142.744500 | 40793.524893 | 201.974070 | 0.185789 |
| V2 | train | 56 | 53.049423 | 5403.782367 | 73.510424 | 0.767897 |
| V2 | validation | 56 | 98.824754 | 18594.172511 | 136.360451 | 0.628873 |
| sklearn_V1 | train | 11 | 90.791357 | 15179.165470 | 123.203756 | 0.348025 |
| sklearn_V1 | validation | 11 | 142.744260 | 40793.424239 | 201.973821 | 0.185791 |
| sklearn_V2 | train | 56 | 53.049152 | 5403.781346 | 73.510417 | 0.767897 |
| sklearn_V2 | validation | 56 | 98.825070 | 18594.188808 | 136.360510 | 0.628873 |

Les temps, itérations et indicateurs de convergence pour les cinq comparaisons
figurent dans le JSON et le notebook 04. La moyenne naïve est calculée sur train
seulement. sklearn est ajusté indépendamment sur train et ne remplace jamais NumPy.

## E. Sélection avant test

V2 retenu sur MAE validation brute : 98.824754,
contre 142.744500 pour V1.
À égalité à 1e-9 près, V1 est privilégié ; aucune égalité ici. Pas de refit sur
train+validation. Politique application : max(0, prédiction brute), comparée sur
validation avant test. L'arrondi demi vers le haut est facultatif pour l'affichage
et n'entre dans aucune métrique. Le champ test_targets_loaded=False du manifeste
décrit l'instant du verrouillage, pas l'état après cette campagne finale.

Preuves chronologiques :

- Verrouillage : 2026-12-16T13:34:41.497756+00:00.
- Reçu de campagne créé : 2026-12-16T13:35:10.184948+00:00.
- Début de chargement test : 2026-12-16T13:35:10.185605+00:00.
- SHA-256 sélection : `66d2f7537affb4d2306916196fea744f9e7ef9f5d9b844a97c196778906cced3`.

La liste des cinq modèles, les deux politiques de comparaison, préprocesseurs,
ordre des features et empreintes sont fixés dans selection_manifest.json avant
lecture des cibles test. Une seule campagne : phase_7_final_test_001.

## F. Performances finales test — modèles figés

| Modèle test | MAE brute | MSE brute | RMSE brute | R² brut | Prédictions négatives |
| --- | --- | --- | --- | --- | --- |
| Mean Baseline | 168.321274 | 51529.011189 | 227.000025 | -0.122410 | 0 |
| V1 | 131.523845 | 38899.130317 | 197.228624 | 0.152695 | 22 |
| V2 | 101.124060 | 19559.575948 | 139.855554 | 0.573951 | 282 |
| sklearn_V1 | 131.523605 | 38899.041074 | 197.228398 | 0.152697 | 22 |
| sklearn_V2 | 101.124226 | 19559.611231 | 139.855680 | 0.573951 | 282 |

## G. Améliorations relatives de MAE

Pourcentage = 100 × (MAE référence − MAE candidate) / MAE référence.
Une valeur négative signifierait une dégradation ; aucune des comparaisons suivantes
n'est négative. Sorties brutes : V1 vs moyenne 21.861 %, V2 vs moyenne
39.922 %, V2 vs V1 23.114 %.
Sorties non négatives : V2 vs moyenne 41.443 %,
V2 vs V1 24.986 %. Aucun nouveau modèle sélectionné après test.

## H. Références numériques sklearn

| Représentation | Écart MSE train | Écart maximal prédiction train | Écart maximal poids/biais | Écart maximal prédiction test |
| --- | --- | --- | --- | --- |
| V1 | 0.001015895 | 2.027789 | 2.031803 | 0.003998 |
| V2 | 0.001020942 | 2.027096 | 2.038880 | 0.017637 |

Les écarts maximaux de coefficients concernent weathersit_4 : trois observations
train seulement et courbure faible. Un écart de MSE train d'environ 0,001 montre
que l'optimisation est proche du minimum de la représentation, sans égalité
exacte des coefficients ni promesse de fiabilité pour la météo extrême.
Les écarts de MSE test peuvent être négatifs : la référence minimise train,
pas test ; ces différences n'entraînent aucun réglage.

## I. Sorties négatives et erreurs

Δ = métrique non négative − métrique brute ; aucun arrondi des prédictions.

| Modèle | Partition | Négatifs | MAE brute → non négative | Δ MAE | Δ MSE | Δ RMSE | Δ R² |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | validation | 0 | 142.744500 → 142.744500 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| V1 | test | 22 | 131.523845 → 131.393790 | -0.130055 | -8.732228 | -0.022139 | 0.000190 |
| V2 | validation | 26 | 98.824754 → 98.657637 | -0.167117 | -9.704213 | -0.035588 | 0.000194 |
| V2 | test | 282 | 101.124060 → 98.563819 | -2.560240 | -155.543954 | -0.557198 | 0.003388 |

Sur test, V2 non négatif : MAE 98.563819,
MSE 19404.031994, RMSE 139.298356,
R² 0.577339.
Résidu = observé − prédit brut. Moyenne 84.351166, médiane
62.268960, écart-type population 111.554725.
2148 sous-estimations, 452 surestimations, aucun résidu exactement nul.
Les pointes et fortes demandes sont souvent sous-estimées. La forme systématique
des résidus est compatible avec des limites de représentation et une dérive
temporelle, sans démontrer une causalité. Les diagnostics ne modifient aucun modèle.
Seuils de demande fixés sur train : faible ≤34, moyenne ]34,234], forte >234.

| Regroupement test | Groupe | Effectif | MAE brute | Résidu moyen brut |
| --- | --- | --- | --- | --- |
| workingday | 0 | 863 | 95.577 | 72.028 |
| workingday | 1 | 1737 | 103.880 | 90.474 |
| weathersit | 1 | 1552 | 108.003 | 91.765 |
| weathersit | 2 | 862 | 92.259 | 78.849 |
| weathersit | 3 | 186 | 84.812 | 47.988 |
| weathersit | 4 | 0 | Indisponible | Indisponible |
| demand | low | 536 | 28.731 | 8.694 |
| demand | middle | 999 | 54.599 | 23.946 |
| demand | high | 1065 | 181.200 | 179.090 |
| hour | 0 | 109 | 35.931 | 28.992 |
| hour | 1 | 108 | 34.398 | 22.957 |
| hour | 2 | 108 | 27.123 | 13.354 |
| hour | 3 | 105 | 26.259 | 11.119 |
| hour | 4 | 107 | 25.635 | 10.112 |
| hour | 5 | 108 | 25.624 | 16.001 |
| hour | 6 | 108 | 44.482 | 39.726 |
| hour | 7 | 108 | 124.131 | 108.354 |
| hour | 8 | 108 | 212.085 | 181.802 |
| hour | 9 | 108 | 111.303 | 102.295 |
| hour | 10 | 108 | 87.300 | 78.905 |
| hour | 11 | 108 | 110.300 | 101.297 |
| hour | 12 | 108 | 141.506 | 127.104 |
| hour | 13 | 109 | 135.785 | 121.378 |
| hour | 14 | 109 | 133.946 | 118.263 |
| hour | 15 | 109 | 144.741 | 128.839 |
| hour | 16 | 109 | 177.080 | 159.312 |
| hour | 17 | 109 | 236.940 | 194.298 |
| hour | 18 | 109 | 202.227 | 152.079 |
| hour | 19 | 109 | 135.717 | 97.954 |
| hour | 20 | 109 | 90.815 | 74.101 |
| hour | 21 | 109 | 64.738 | 52.771 |
| hour | 22 | 109 | 50.818 | 41.927 |
| hour | 23 | 109 | 43.108 | 36.962 |

weathersit=4 est absent du test : évaluation indisponible, jamais MAE=0 inventée.

## J. Livrables et inférence

Modules metrics/training/evaluation ; scripts train_models/evaluate_models ;
notebooks 04 et 05 exécutés avec bikeshare-demand. Les notebooks réutilisent les
résultats figés, sans fit. Modèles JSON dans models/trained, registre versionné,
manifestes, références et prédictions CSV transparents, sans pickle.
Rechargement NumPy/préprocesseur : égalité exacte des prédictions train/validation.
Chaîne vérifiée sur une observation réelle train : sept champs bruts → état
rechargé → prédiction. predict_observation expose raw/non_negative/display_integer.
Une relance des scripts vérifie les empreintes, réutilise le cache et ne refait
ni entraînement ni campagne finale ; toute nouvelle expérience exige un protocole.
Onze figures PNG à 300 DPI, inspectées ; leurs octets correspondent aux images
embarquées dans les notebooks :

- [01_convergence.png](figures/model_evaluation/01_convergence.png)
- [02_learning_rates.png](figures/model_evaluation/02_learning_rates.png)
- [03_validation_metrics.png](figures/model_evaluation/03_validation_metrics.png)
- [04_test_metrics.png](figures/model_evaluation/04_test_metrics.png)
- [05_actual_vs_predicted.png](figures/model_evaluation/05_actual_vs_predicted.png)
- [06_residual_distribution.png](figures/model_evaluation/06_residual_distribution.png)
- [07_residual_vs_prediction.png](figures/model_evaluation/07_residual_vs_prediction.png)
- [08_temporal_window.png](figures/model_evaluation/08_temporal_window.png)
- [09_hourly_mae.png](figures/model_evaluation/09_hourly_mae.png)
- [10_hourly_profiles.png](figures/model_evaluation/10_hourly_profiles.png)
- [11_sklearn_comparison.png](figures/model_evaluation/11_sklearn_comparison.png)

## K. Validation technique

`206 passed in 15.20s` : 194 anciens + 12 nouveaux, zéro échec, aucun skip/xfail.
`python -m pip check` : `No broken requirements found.`.
Les commandes exactes et sorties complètes sont dans model_validation.json.
Deux notebooks exécutés, aucune cellule en erreur. Audit dataset permanent PASS,
avec les quatre avertissements documentaires historiques. Aucun ancien test changé.

## L. Difficultés, limites et application

Un précontrôle -k trop large a appelé un test d'intégration avant le verrouillage :
le garde-fou a correctement refusé l'accès. Les six tests unitaires ciblés, puis
les douze tests d'intégration et toute la suite ont ensuite réussi.
Matplotlib a signalé un cache utilisateur non accessible ; les figures ont été
générées. Les validations suivantes utilisent MPLCONFIGDIR dans les temporaires
locaux. Jupyter émet ses avertissements Windows Proactor/TCP ; les kernels sont
explicitement liés à 127.0.0.1, sans désactivation de sécurité ni serveur public.

- Modèle affine des features ; interactions limitées et profils saisonniers contraints.
- Données historiques Washington D.C. 2011–2012 ; dérive temporelle possible.
- 165 créneaux absents non imputés ; observations disponibles seulement.
- Trois cas weathersit=4 sur train ne prouvent aucune généralisation ; catégories absentes non évaluables.
- Les locations observées ne mesurent pas la demande non satisfaite ni les ruptures de stock.
- Aucune garantie de généralisation à une autre ville ou période.
- Ambiguïtés documentaires des saisons/températures, unité du vent et fuseau non confirmé.

La future application devra afficher une estimation non négative, garder la
sortie brute traçable et signaler la portée historique du modèle. Ne pas présenter
ces nombres comme une mesure des demandes non satisfaites ou une garantie de
généralisation. Les candidates supplémentaires restent des pistes pour une nouvelle
expérience autorisée, sans optimiser sur ce test déjà observé.

## M. Intégrité et arrêt

108 fichiers antérieurs protégés identiques, dont sources brutes, partitions,
préprocesseurs, ancien algorithme NumPy, 194 tests, notebooks et rapports antérieurs.
Les 21 règles permanentes et les 146 versions applicatives sont conservées.
Seuls README, périmètre AGENTS et .gitattributes sont modifiés. Les règles -text
protègent les artefacts signés contre core.autocrlf sans configuration globale.
Git : zéro commit, distant ou entrée d'index ; nouveaux livrables suivables.
Nettoyage et contrôle des processus consignés dans l'audit final.
Arrêt après les phases 6/7 ; aucune page Streamlit ni animation définitive créée.

Validation finale : PASS. Seuls les temporaires de cette étape ont été supprimés,
après contrôle des chemins. Empreintes des 108 fichiers protégés, manifeste et
146 versions revérifiés. Un incident d'encodage stdin PowerShell dans le nouveau
périmètre AGENTS a été corrigé en UTF-8 ; les 21 règles permanentes sont identiques.
