# Contrat de prédiction futur — étape 1.4

Spécification, pas moteur de prédiction. Source de vérité : [feature_spec.json](../config/feature_spec.json). Les unités et ambiguïtés viennent du [dictionnaire](data_dictionary.json) et des [conventions](data_conventions.md).

Les formulations futures ci-dessous conservent le contrat de conception validé
en 1.4. La phase 3 implémente désormais sa validation d'entrée et les transformations,
sans implémenter le moteur de prédiction ni modifier les sorties promises.
Voir la mise en œuvre à la fin de ce document et le rapport de preprocessing.

## Entrées sources dans un ordre stable

| Ordre | Variable | Type attendu | Domaine autorisé | Domaine observé (référence) | Unité / code |
| --- | --- | --- | --- | --- | --- |
| 1 | season | integer (booléen refusé) | {"kind": "integer_category", "values": [1, 2, 3, 4]} | {"minimum": 1, "maximum": 4, "values": [1, 2, 3, 4]} | {"original": null, "dataset": "code catégoriel"} |
| 2 | hr | integer (booléen refusé) | {"kind": "integer_category", "values": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]} | {"minimum": 0, "maximum": 23, "values": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]} | {"original": null, "dataset": "heure codée, pas une durée"} |
| 3 | workingday | integer (booléen refusé) | {"kind": "integer_category", "values": [0, 1]} | {"minimum": 0, "maximum": 1, "values": [0, 1]} | {"original": null, "dataset": "code binaire"} |
| 4 | weathersit | integer (booléen refusé) | {"kind": "integer_category", "values": [1, 2, 3, 4]} | {"minimum": 1, "maximum": 4, "values": [1, 2, 3, 4]} | {"original": null, "dataset": "code catégoriel"} |
| 5 | temp | number (booléen refusé) | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | {"minimum": 0.02, "maximum": 1.0, "values": null} | {"original": "°C", "dataset": "sans dimension"} |
| 6 | hum | number (booléen refusé) | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | {"minimum": 0.0, "maximum": 1.0, "values": null} | {"original": "%", "dataset": "sans dimension"} |
| 7 | windspeed | number (booléen refusé) | {"kind": "real", "minimum": 0, "maximum": 1, "finite_only": true} | {"minimum": 0.0, "maximum": 0.8507, "values": null} | {"original": null, "dataset": "sans dimension"} |
Toutes les entrées sont requises, non nulles et finies. Pas de conversion implicite de type ou d’unité. Les clés nommées sont mappées dans cet ordre ; l’ordre/dimension de la future matrice encodée sera défini et conservé avec le preprocessing. Sept sources ne signifie pas sept coefficients après encodage.
season et weathersit sont des catégories entières ; hr est un code horaire cyclique, conservé numérique simple pour V1. workingday est un indicateur entier 0/1. temp/hum/windspeed sont des nombres normalisés [0,1], pas des degrés Celsius ou une vitesse physique.

## Validation et politiques prévues

| Situation | Décision spécifiée |
| --- | --- |
| Champ manquant / null / NaN / infini | Refuser, sans imputation automatique |
| Type invalide ou booléen à la place d’un nombre | Refuser, sans coercition silencieuse |
| Catégorie réellement inconnue ou valeur hors domaine | Refuser |
| Catégorie documentée mais absente de train | Refuser avec avertissement tant qu’une autre politique n’est pas validée |
| Catégorie rare présente dans train | Accepter avec avertissement de faible support ; aucune garantie de bonne estimation |
| Nombre dans le domaine théorique mais hors intervalle observé | Accepter avec avertissement de généralisation limitée |
| Champ modèle supplémentaire, candidat non activé, cible ou variable exclue | Refuser |
| Valeur normalisée fournie comme température/vitesse physique | Aucune conversion implicite, représentation normalisée exigée |
Les domaines observés décrivent le dataset entier pour le diagnostic ; ils ne remplacent pas les domaines théoriques et ne constituent pas des paramètres de preprocessing. L’avertissement d’intervalle concerne les valeurs continues ; il ne contourne jamais le refus d’une catégorie inconnue ou non apprise. Ordre prévu : présence/types, finitude, domaine théorique, support catégoriel train, puis avertissements de rareté ou d’intervalle continu. Le support réellement appris sera constaté sur train uniquement dans l’artefact futur. Aucun registre de catégories apprises n’existe encore.

## Contexte distinct du modèle

dteday peut être conservé dans une enveloppe de contexte séparée pour identification, tri et contrôles calendaires ultérieurs, sans devenir une entrée numérique brute. Le mode météo doit être explicite dans les métadonnées de requête : historical_observed, future_forecast ou manual_scenario ; il ne devient pas une huitième feature. L’horizon de prévision et la provenance des conditions seront documentés ultérieurement.
Les jours ouvrables sont ceux du contexte historique du dataset. Conserver les timestamps naïfs et l’absence de fuseau fourni ; pas de conversion DST arbitraire. Les codes saisonniers restent 1–4 avec leur statut empirique. Les candidats n’entrent pas dans le contrat V1 ; toute activation future impose une version de contrat cohérente.

## Sorties futures

| Champ | Contrat |
| --- | --- |
| prediction_raw | {"type": "number", "finite": true, "negative_allowed": true, "unit": "rentals_per_hour"} |
| prediction_nonnegative | {"type": "number", "nullable": true, "minimum": 0, "policy_status": "DEFERRED"} |
| display_count | {"type": "integer", "nullable": true, "minimum": 0, "policy_status": "DEFERRED"} |
| model_version | {"type": "string", "required": true, "artifact_not_created": true} |
prediction_raw : estimation continue finie en locations/heure, négative éventuellement possible pour une régression non contrainte. prediction_nonnegative et display_count désignent des sorties éventuelles, nulles tant que la politique future n’est pas fixée ; aucun arrondi ou clamp implémenté. model_version identifiera l’artefact et ses conventions effectives ; aucun artefact n’a été créé.
Toute évaluation future distinguera les métriques de la prédiction brute de celles d’une sortie limitée ou arrondie. Aucun résultat numérique, probabilité ou intervalle de confiance promis.

## Limites

Estimer les locations réalisées sous conditions données, sans prétendre mesurer la demande non satisfaite. L’évaluation à météo historique observée est conditionnelle ; elle n’évalue pas toute une chaîne de prévision météo. Généralisation hors période, ville, support météo ou catégories d’entraînement non démontrée.
weathersit=4 : trois observations seulement. Ne pas affirmer qu’une catégorie absente de train est apprise. Les températures physiques et l’unité du vent restent non confirmées. Aucun remplissage des 165 créneaux absents. Aucun moteur d’entrée, de transformation ou de prédiction créé à cette étape.

## Mise en œuvre du preprocessing — phase 3

`src/preprocessing.py` fournit `BikeSharePreprocessor('V1' ou 'V2')` avec fit,
transform, fit_transform, get_feature_names, save et load. fit reçoit X_train
uniquement ; transform ne modifie pas l'état. Les champs nommés sont remappés
dans l'ordre canonique et les lignes restent dans l'ordre fourni.

Les états `models/preprocessors/v1.json` et `v2.json` contiennent le support
réel de train, les références et paramètres. V1 produit 11 colonnes, V2 56,
sans intercept. Les moyennes et écarts-types population ddof=0 sont appris sur
train ; les indicateurs restent 0/1. Une constante utilise une échelle 1.
Catégorie valide mais absente de train : avertissement puis erreur explicite.
Support train <20 : avertissement de rareté ; continu dans [0,1] mais hors bornes
train : avertissement d'extrapolation, sans clipping ni réajustement.

Les sept sources d'entrée restent celles du tableau initial : aucun champ
supplémentaire n'est implicitement accepté, même s'il s'agit d'une candidate.
Le contexte date/mode météo doit rester séparé de ces champs ; la future application
sera responsable de cette enveloppe. Aucune sortie de prédiction n'est calculée.
La liste exacte, les formules, interactions horaires et empreintes sont dans
[preprocessing_report.md](../reports/preprocessing_report.md) et
`data/processed/manifest.json`. Ces artefacts décrivent des transformations,
pas des modèles entraînés.
