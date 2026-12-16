# Architecture et frontières de responsabilité

Le modèle principal est `LinearRegressionScratch` dans `src/linear_regression.py`.
Les modules scientifiques restent indépendants de Streamlit. Aucun service de
l'application ne réentraîne le modèle, ne réajuste le preprocessing ou ne choisit
un modèle à partir du test. Les références sklearn restent comparatives.

## Pipeline scientifique

![Pipeline scientifique](figures/pipeline.svg)

`config/split_spec.json` fixe les dates et effectifs. `data/processed/manifest.json`
décrit les matrices et empreintes. Les modèles sélectionnés et le registre dans
`models/trained/` lient représentations, coefficients, métriques et politique.
L'audit recalcule seulement les métriques des prédictions test déjà archivées.

## Preprocessing

![Preprocessing](figures/preprocessing.svg)

Sept champs canoniques, validation stricte, encodage avec références et paramètres
appris sur train. V1 produit 11 features, V2 56, sans colonne de biais. `casual`,
`registered` et `cnt` sont exclus des entrées. Voir le
[contrat historique et sa mise en œuvre](prediction_contract.md) et le
[rapport de préparation](../reports/preprocessing_report.md).

## Algorithme principal

![Descente de gradient](figures/gradient_descent.svg)

MSE sans facteur 1/2 ; gradients avec facteur 2 ; mise à jour simultanée de w/b.
La convergence dépend de la norme du gradient augmenté. Atteindre le budget ne
signifie pas convergence. Les valeurs non finies ou la divergence lèvent une erreur.
Les états JSON vérifient dimensions, historiques et checksum au chargement.
Les dérivations complètes sont dans [les mathématiques](linear_regression_math.md).

## Service d'inférence

![Inférence](figures/inference.svg)

`application/services/inference.py` vérifie le registre et les artefacts puis
recharge le même préprocesseur et le modèle V2. `predict(DataFrame)` accepte une
ou plusieurs lignes. Sorties : brute, non négative, entier d'affichage et alertes.
L'arrondi est séparé des métriques et des totaux continus. Les scénarios et journées
conditionnelles sont assemblés dans `services/advanced.py`, sans nouveau modèle.

## Application

![Architecture Streamlit](figures/streamlit.svg)

| Couche | Emplacement | Responsabilité |
|---|---|---|
| Navigation | application/app.py | Huit pages en trois groupes Explore / Predict / Understand et contrôle initial des artefacts |
| Vues | application/pages/ | Affichage, saisie, erreurs et téléchargements |
| Composants | application/components/ | Contrôles, cartes, graphiques et styles |
| Services | application/services/ | Inférence, lecture des données/rapports, cache |
| Science | src/ | Préparation, calculs NumPy, protocole et métriques |
| Contrats / états | config/, models/, data/processed/ | Paramètres et ordres sauvegardés |

Les caches sont indexés par empreintes de contenu. Le modèle est une ressource
partagée ; données et rapports sont lus via les caches de données. Les comparaisons
et journées retirent les résultats qui ne correspondent plus aux conditions actuelles.
La prédiction individuelle applique aussi cette invalidation, avec une signature
liant les sept valeurs et l’empreinte du modèle.
L'EDA interactive charge seulement train ; les performances affichées proviennent
des rapports figés et des prédictions archivées.

## Documentation et historique

Le [notebook principal](../notebooks/BikeShare_Demand_AI.ipynb) est le support de
lecture complet. Les cinq notebooks intermédiaires et anciens rapports restent
des preuves datées : leurs mentions de phases futures décrivent leur état à cette
date. Le README, ce document et le rapport technique final décrivent l'état courant.

## Présentation et médias locaux

Les sections et cartes utilisent leurs propres classes CSS ; le thème et les
rayons des widgets sont configurés par les options natives Streamlit. Les contrôles
partagés se replient via st.columns(wrap=True). Analytics ne construit que les
deux ou trois graphiques de la section choisie, contre neuf auparavant ; aucun
gain de latence universel n’est déduit de cette réduction.

Les SVG du logo utilisent st.logo ; l’illustration de l’accueil est une image SVG
encodée localement. Le lecteur st.video référence les MP4 validés dans video/animations,
sans autoplay ni service externe. Les alertes, l’ordre des features et le calcul
des prédictions restent dans les services existants, inchangés pendant l’audit final.
