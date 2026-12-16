# Phase 9 — Scenario Comparison et 24h Forecast

Validation du 16 décembre 2026, 14:33 UTC. **PASS fonctionnel ; statut global
PARTIAL uniquement pour la revue visuelle desktop/mobile non réalisée.**
Les phases suivantes ne sont pas commencées.

## Fonctionnalités réalisées

- Navigation native à huit pages ; Overview présente les huit destinations.
- Scenario Comparison : sept entrées pour A/B, six presets documentés et
  modifiables, copie A→B, inversion, Reset, mode où seule une variable change.
  Nombre affiché arrondi, sorties brutes/non négatives continues, différence
  signée B−A et absolue, variation relative, graphique Plotly, tableau et CSV.
  Variation relative non définie si A non négatif = 0 ; aucune causalité revendiquée.
- 24h Forecast : Simple à météo constante ; Advanced avec tableau éditable de
  24 heures fixes, saison et workingday communs. Validation atomique par le
  service existant, un seul appel batch, courbe, total/moyenne, pointe/minimum,
  nombre d'heures clippées, avertissements contextualisés par heure et CSV.
- Totaux, moyennes et écarts calculés avant arrondi, sur max(0, prediction_raw).
  L'argmax/argmin sélectionne la première heure chronologique en cas d'égalité.
  L'arrondi d'affichage reste floor(non_negative + 0.5).
- Contrôles réellement communs factorisés avec Demand Prediction. Humidité UI
  en pourcentage convertie explicitement ; hum dans le tableau et CSV en [0,1].
  Température et vent normalisés, sans unité physique inventée.
- Résultats/export invalidés après modification des hypothèses ou du modèle.
  Aucune seconde implémentation de preprocessing, aucun entraînement ou météo externe.

## Presets : sept valeurs exactes

Hypothèses illustratives, pas des observations du dataset ni une météo acquise.
« Sunny » désigne ici le code 1 (clair ou partiellement nuageux). Les éventuels
libellés Monday/Sunday resteraient illustratifs : V2 utilise workingday, pas weekday.

| Preset | season | hr | workingday | weathersit | temp | hum | windspeed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rainy working-day morning | 2 | 8 | 1 | 3 | 0.5 | 0.8 | 0.25 |
| Sunny non-working-day morning | 2 | 8 | 0 | 1 | 0.5 | 0.5 | 0.15 |
| Morning rush hour | 2 | 8 | 1 | 1 | 0.5 | 0.6 | 0.15 |
| Evening rush hour | 2 | 17 | 1 | 1 | 0.5 | 0.6 | 0.15 |
| Clear weather | 2 | 12 | 1 | 1 | 0.6 | 0.5 | 0.15 |
| Adverse weather | 2 | 12 | 1 | 4 | 0.6 | 0.85 | 0.35 |

## Exemple réellement calculé : comparaison

V2 rechargé depuis ses artefacts verrouillés, version phase_6_7_v1.
Les sept entrées sont les deux premières lignes du tableau ci-dessus.

| Scénario | Brute | Non négative | Entier affiché |
| --- | ---: | ---: | ---: |
| A — Rainy working-day morning | 383.0844085754328 | 383.0844085754328 | 383 |
| B — Sunny non-working-day morning | 156.01055177281077 | 156.01055177281077 | 156 |

B−A = −227.07385680262203 ; écart absolu = 227.07385680262203 ; variation
relative = −59.27514973711313 %. Plusieurs entrées diffèrent ; le modèle ne
permet pas d'attribuer cet écart à une cause météorologique ou calendaire.

## Exemple réellement calculé : journée conditionnelle

Preset Morning rush hour, avec **hr remplacé par 0 à 23** : season=2,
workingday=1, weathersit=1, temp=0.5, hum=0.6, windspeed=0.15.

- Total continu non négatif : **4889.119734155269** locations estimées.
- Moyenne : **203.71332225646952** par heure.
- Pointe : **17:00**, **464.6589753017589**.
- Minimum : **03:00**, **61.15250114237574**.
- Heures clippées : **0**.

Il s'agit d'une estimation selon ces conditions imposées, sans date réelle,
météo observée ni garantie de performance opérationnelle. Les limites de
Washington D.C. 2011–2012 et de sous-estimation des fortes demandes demeurent.

## Tests exécutés

Toutes les commandes utilisent Python 3.13.15 de .venv, sans activation micromamba.
Streamlit 1.68.0, Plotly 7.2.0, pytest 9.2.0 ; aucun paquet ajouté ou modifié.

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_advanced_features.py tests/test_application.py -v --basetemp=.venv/.phase9-validation/unit-tmp -o cache_dir=.venv/.phase9-validation/pytest-cache
# 29 passed in 11.55s

$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
$env:PATH = $texBin + ';' + $env:PATH
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.phase9-validation/full-tmp -o cache_dir=.venv/.phase9-validation/full-cache
# 235 passed in 22.27s

.\.venv\Scripts\python.exe -m pip check
# No broken requirements found.
```

Les chemins temporaires ci-dessus appartiennent à cette validation, puis sont
nettoyés. Pour les exécutions habituelles, omettre --basetemp et -o cache_dir.

| Contrôle réellement exécuté | Résultat | Statut |
| --- | --- | --- |
| 221 tests historiques, fichiers inchangés | Tous réussis dans la suite complète | PASS |
| 14 nouveaux cas collectés | Tous réussis, sans skip/xfail | PASS |
| Comparaison réelle, identité, référence nulle, inversion | Sorties V2 et formules d'écart vérifiées | PASS |
| 24 lignes ordonnées, batch vs individuel | Équivalence numérique ; un seul appel batch | PASS |
| Somme avant arrondi, moyenne, clipping, pointe | Assertions indépendantes sur les sorties réelles | PASS |
| Égalités | Sorties synthétiques explicitement limitées au test du réducteur, première heure retenue | PASS |
| Advanced valide/invalide | Météo par heure ; NaN, infini, hors domaine et code fractionnaire rejetés | PASS |
| Erreur d'une ligne dans l'éditeur Streamlit | Message explicite, aucun ancien résultat ni total incomplet | PASS |
| Export CSV | Conditions et valeurs continues relues sans altération significative | PASS |
| Anciennes six pages + deux nouvelles via navigation native AppTest | Aucune exception ; nouvelles pages calculées réellement | PASS |
| Actions UI | Presets, copie, inversion, une variable, Reset et invalidation après changement | PASS |
| Absence d'entraînement | fit NumPy et preprocessing remplacés par une erreur dans un test ; deux pages restent fonctionnelles | PASS |
| pip check | No broken requirements found. | PASS |

## Serveur et navigation

Commande de lancement reproductible :

```powershell
.\.venv\Scripts\python.exe -m streamlit run application/app.py --server.address=127.0.0.1 --server.headless=true
```

La validation temporaire ajoutait --server.port=65284,
--server.fileWatcherType=none et --browser.gatherUsageStats=false.
Serveur possédé par le validateur : PID 59636, démarrage en 1.114 s.

| Requête sur http://127.0.0.1:65284 | Résultat |
| --- | --- |
| / | HTTP 200 |
| /data-explorer | HTTP 200 |
| /data-analytics | HTTP 200 |
| /demand-prediction | HTTP 200 |
| /scenario-comparison | HTTP 200 |
| /24h-forecast | HTTP 200 |
| /model-performance | HTTP 200 |
| /how-it-works | HTTP 200 |
| /_stcore/health | HTTP 200, corps ok |

Chaque route retourne la coque HTML de Streamlit (7863 octets) ; cela ne prouve
pas à lui seul l'exécution des pages. Leur navigation et leur fonctionnement
sont vérifiés séparément par AppTest depuis application/app.py.
Serveur de validation arrêté ; port fermé. Son code de sortie 1 provient de
terminate sous Windows, après les réponses HTTP réussies.
Les processus Streamlit préexistants, sans les paramètres du validateur,
n'ont pas été arrêtés ou modifiés.

## Intégrité et périmètre

Avant modification : empreintes SHA-256 de 162 fichiers permanents et inventaire
de 147 distributions (146 applicatives + pip). **157 fichiers existants protégés
inchangés octet pour octet**, dont toutes les données brutes, matrices,
préprocesseurs, modèles, sources mathématiques, anciens tests et rapports
scientifiques. Les seuls cinq fichiers existants modifiés sont listés ci-dessous.
requirements et lock inchangés ; les 146 versions du lock correspondent aux
installations réelles et les 147 distributions restent identiques à l'inventaire initial.
Les 21 règles permanentes AGENTS sont préservées par comparaison SHA-256 du préfixe.
Git : racine correcte, aucun distant, zéro commit et index vide ; aucun commit créé.
Les nouveaux fichiers sont suivables ; .venv et le dossier de validation sont ignorés.

## Fichiers

| Chemin | Action et rôle |
| --- | --- |
| AGENTS.md | Seul périmètre adapté à la phase 9 |
| README.md | Huit pages, règles de calcul, état et commandes |
| application/app.py | Deux routes ajoutées |
| application/pages/overview.py | Huit cartes de navigation |
| application/pages/demand_prediction.py | Réutilisation des contrôles partagés, anciennes clés conservées |
| application/components/conditions.py | Nouveau composant commun, conventions et conversion hum |
| application/services/advanced.py | Assemblage des hypothèses, batch existant, résumés, signatures et CSV |
| application/pages/scenario_comparison.py | Nouvelle page de comparaison |
| application/pages/forecast.py | Nouvelle page de journée conditionnelle |
| tests/test_advanced_features.py | 14 nouveaux tests, avec artefacts réels et contrôles UI |
| reports/advanced_features_validation.md | Ce rapport permanent |

## Difficultés et limites

- Accès navigateur : cua.getState retourne browsers=[] et
  « The browser access host is unavailable ». Une vérification, puis arrêt
  des tentatives conformément à la demande. **Aucune capture disponible**,
  revue desktop/mobile non exécutée ; les composants natifs et colonnes
  adaptatives restent à inspecter visuellement sur les huit pages.
- Le premier validateur temporaire contrôlait le socket immédiatement après
  terminate : assertion de fermeture échouée malgré l'arrêt du processus.
  Vérification séparée : port 59651 fermé (connect_ex 10061), aucun serveur
  de cette tentative restant. Correction ciblée dans le validateur temporaire :
  attente bornée de cinq secondes maximum de fermeture du port. Nouvelle
  exécution entièrement réussie ; aucune modification de l'application nécessaire.
- La méthode de test de l'éditeur utilise son état de session, car AppTest
  n'expose pas de commande d'édition de cellule native. L'erreur est réellement
  propagée par Streamlit jusqu'au service ; ce test ne remplace pas une revue visuelle.
- Nettoyage : le contexte de validation élevé ne pouvait pas supprimer le cache
  pytest créé par le contexte standard. Ce cache a été supprimé depuis son
  contexte propriétaire, puis le dossier temporaire exclusif de phase 9 a été
  entièrement supprimé après vérification des chemins et de l'absence de liens.
  Aucun fichier préexistant supprimé. Les deux ports de validation (59651 et
  65284) sont fermés et le PID 59636 absent lors du contrôle final.
- Catégorie météo 4 : trois observations train seulement. Extrapolation et
  clipping sont visibles. Aucun intervalle de confiance, effet causal,
  conversion physique non validée ou nouvelle performance scientifique annoncé.

Arrêt après la phase 9. Animations définitives et supports de soutenance non commencés.
