# Ressources pour la future présentation Canva

Sélection réelle du 16 décembre 2026. Aucun diaporama ni PowerPoint créé.
Les figures scientifiques ont été inspectées et sont copiées sans recalcul.
Les captures d’interface sélectionnées proviennent du contrôle natif Chrome
autorisé : **1707 × 1067 pixels**, format JPEG réel, sans reconstruction ni
agrandissement artificiel. Les copies sont identiques octet pour octet aux sources.

| Ressource | Origine | Rôle et précautions |
|---|---|---|
| [logo.svg](assets/logo.svg) | application/assets/logo.svg | Identité vectorielle locale ; texte clair à placer sur fond navy. |
| [eda_hourly_profiles.png](assets/eda_hourly_profiles.png) | reports/figures/eda/07_hourly_profiles.png | Profils horaires observés, train uniquement, comparés selon workingday. |
| [eda_target_distribution.png](assets/eda_target_distribution.png) | reports/figures/eda/01_target_distribution.png | Distribution et dispersion de cnt sur train ; pas de suppression des extrêmes. |
| [model_convergence.png](assets/model_convergence.png) | reports/figures/model_evaluation/01_convergence.png | Historiques réels V1/V2, excès de MSE au-dessus de sklearn, échelle logarithmique. |
| [test_model_comparison.png](assets/test_model_comparison.png) | reports/figures/model_evaluation/04_test_metrics.png | Comparaison test archivée, sorties brutes : baseline, V1, V2 et références sklearn. |
| [manim_gradient.png](assets/manim_gradient.png) | reports/figures/manim/03_gradient_descent_04.png | Image réelle de la vidéo 03 à 18,5 s : gradients et exemple synthétique. |
| [manim_real_convergence.png](assets/manim_real_convergence.png) | reports/figures/manim/04_model_convergence_05.png | Image réelle de la vidéo 04 à 22 s : résultats test figés, choix V2 antérieur au test. |
| [pipeline.svg](assets/pipeline.svg) | docs/figures/pipeline.svg | Schéma vectoriel existant du pipeline scientifique. |
| [inference.svg](assets/inference.svg) | docs/figures/inference.svg | Schéma vectoriel existant du preprocessing et du modèle partagés. |
| [ui_overview.jpg](assets/ui_overview.jpg) | reports/screenshots/after/desktop/01_overview.jpg | Accueil réel : hero, vélo, navigation groupée et indicateurs sourcés. |
| [ui_analytics.jpg](assets/ui_analytics.jpg) | reports/screenshots/after/desktop/03_data_analytics.jpg | Vue réelle Demand patterns sur train, sans métrique inventée. |
| [ui_scenarios.jpg](assets/ui_scenarios.jpg) | reports/screenshots/after/desktop/05_scenario_results.jpg | Résultats réels Rainy/Sunny : 383,08 contre 156,01 en continu ; différence non causale. |
| [ui_forecast.jpg](assets/ui_forecast.jpg) | reports/screenshots/after/desktop/06_forecast_summary.jpg | Journée conditionnelle par défaut, season=1 : total 4145,055030908656, pointe 17 h. Hypothèses différentes du preset season=2 du notebook. |
| [ui_performance.jpg](assets/ui_performance.jpg) | reports/screenshots/after/desktop/07_model_performance.jpg | Évaluation test brute figée de V2 et références. |
| [ui_how_it_works.jpg](assets/ui_how_it_works.jpg) | reports/screenshots/after/desktop/08_how_it_works.jpg | Pipeline interactif et mathématiques de l’application réelle. |
| [icon.svg](assets/icon.svg) | application/assets/icon.svg | Icône vectorielle lisible sur fond clair ou sombre ; complément du wordmark. |

## Captures et limites

Les six captures sélectionnées sont aussi disponibles dans
reports/screenshots/presentation/. Les autres captures sont des preuves de revue,
pas toutes des ressources de soutenance. Les fichiers *_viewport.jpg montrent le
viewport 390×844 avec l’interface DevTools autour : ils ne sont pas des captures
de téléphone physique. Les trois autres viewports (1920×1080, 1366×768, 768×1024)
ont été ouverts sur How It Works ; il ne s’agit pas d’une matrice exhaustive des
huit pages à chaque dimension.

La capture mobile native 780×1688 correspond à un viewport 390×844, DPR=2,
avant la correction finale de l’icône. La capture de prédiction desktop précède
le compactage final ; leurs noms le précisent et elles sont exclues de la sélection.
La preuve mobile Scenario Comparison comporte une notification IDM tierce :
elle est également exclue. Pas de capture BEFORE disponible : accès navigateur
initialement indisponible. La revue finale a été interrompue par Échap utilisateur.

Les graphiques test décrivent une évaluation déjà verrouillée. R² n’est pas un
taux de prédictions correctes. Préserver les étiquettes synthétiques des exemples
Manim. Attribution des données : UCI Bike Sharing, Hadi Fanaee-T (2013),
CC BY 4.0, DOI 10.24432/C5W894. Logo clair à placer sur fond navy ; icon.svg convient
aux petits formats. Aucun logo institutionnel ni identité d’étudiant inventé.
