# Phase 8 — validation de l'application Streamlit

Date UTC : 2026-12-16T14:15:24.752945+00:00. **Statut global : PARTIAL. Validation fonctionnelle : PASS.**
La revue visuelle desktop/mobile est non exécutée, sans capture fabriquée.

## A. Architecture et périmètre

application/app.py utilise st.navigation/st.Page de Streamlit 1.68.0.
Six vues dans pages/, composants et Plotly dans components/, SVG/CSS locaux dans
assets/, services séparés pour inférence, données, cache et démonstration synthétique.
.streamlit/config.toml définit le thème et l'écoute localhost, sans réglage global.
Aucun réentraînement, nouveau résultat scientifique ou fonctionnalité de phase 9.

## B. Pages et fonctions vérifiées

| Page | Smoke test |
| --- | --- |
| Overview | PASS AppTest |
| Data Explorer | PASS AppTest |
| Data Analytics | PASS AppTest |
| Demand Prediction | PASS AppTest |
| Model Performance | PASS AppTest |
| How It Works | PASS AppTest |

- Overview : KPI et provenance, politiques brutes/non négatives, profils train et split.
- Explorer : train seulement, dates/saison/heure/jour/météo, colonnes, pagination,
  export CSV en mémoire et dictionnaire anglais chargé depuis le JSON validé.
- Analytics : distribution, profils ouvrables, heatmap, saisons, météo, corrélations,
  temp/atemp ; observations filtrées et effectifs, sans conclusion causale.
- Prediction : sept entrées, conversion explicite hum=humidité%/100, soumission,
  affichage, avertissements, détails techniques et réinitialisation.
- Performance : résultats sauvegardés et références, choix partition/politique,
  convergence, temps, hyperparamètres, prédictions/résidus test archivés et limites.
- How It Works : formules st.latex, encodage, standardisation, fuite de données et
  descente synthétique interactive ; aucun ajustement du véritable modèle.

## C. Service d'inférence et cache

ModelService est indépendant de Streamlit : registre → sélection verrouillée →
vérification SHA-256 → BikeSharePreprocessor.load → LinearRegressionScratch.load.
L'ordre des 56 features est contrôlé. Les sept champs doivent être strictement
conformes ; casual, registered et cnt supplémentaires sont refusés.
predict accepte une ou plusieurs lignes, conserve leur ordre et ne modifie pas
les entrées. Le preprocessing et la régression ne sont pas dupliqués.
Les sorties exposent prediction_raw, prediction_nonnegative, display_count,
avertissements et version. Arrondi : floor(max(0,raw)+0.5), uniquement pour affichage.
Catégories rares, extrapolation dans [0,1] et clipping sont signalés en anglais.
Aucune conversion Celsius/vent physique ni confiance inventée.

st.cache_resource conserve le service ; st.cache_data conserve les lectures.
Les clés utilisent les empreintes réelles. Un fichier changé invalide le cache ;
un modèle corrompu est refusé, sans retour silencieux à une ancienne instance.
Le résultat du formulaire est aussi invalidé si l'empreinte du modèle change.

## D. Vérification réelle d'inférence

Première observation réelle de train : {"hr": 0, "hum": 0.81, "season": 1, "temp": 0.24, "weathersit": 1, "windspeed": 0.0, "workingday": 0}.
Modèle V2, version phase_6_7_v1.

| Sortie | Résultat observé |
| --- | ---: |
| prediction_raw | 26.0957248562857 |
| prediction_nonnegative | 26.0957248562857 |
| display_count | 26 |

Égalité exacte avec la prédiction enregistrée à l'entraînement : PASS.
L'équivalence batch et une observation, les valeurs invalides, cas rares, sorties
négatives et fichiers absents/corrompus sont couverts par les tests.

## E. Design et limites du contrôle visuel

Palette : #0F172A, #2563EB, #0D9488, #F59E0B, fond #F8FAFC et surfaces blanches.
Texte turquoise foncé #0F766E pour le contraste ; CSS limité aux classes propres.
Graphiques Plotly interactifs, alt text, infobulles, libellés et sources explicites.
Les profils horaires distinguent aussi les séries par leur type de trait.
L'illustration vélo est un SVG local décoratif, pas une capture de l'application.

Contrastes calculés pour les seules couleurs de texte propres, sans prétendre à
un audit complet d'accessibilité ou de rendu du navigateur :

| Texte | Fond | Rapport | Seuil 4,5:1 |
| --- | --- | --- | --- |
| #0F172A | #F8FAFC | 17.06:1 | PASS |
| #F8FAFC | #0F172A | 17.06:1 | PASS |
| #0F766E | #F8FAFC | 5.23:1 | PASS |
| #64748B | #F8FAFC | 4.55:1 | PASS |
| #2563EB | #FFFFFF | 5.17:1 | PASS |

Accès navigateur : échec réel « The browser access host is unavailable ».
La solution native Chrome a refusé les actions : « user input was detected in
this window ». Aucun onglet utilisateur modifié, aucune capture personnelle
enregistrée. **Six pages testées avec AppTest, mais revue visuelle et mobile non
effectuées. Aucune capture réelle disponible.** Les layouts natifs et media query
sont implémentés ; leur apparence doit encore être inspectée manuellement.

## F. Serveur Streamlit réellement lancé

Commande exécutée : .\.venv\Scripts\python.exe -m streamlit run application/app.py --server.address=127.0.0.1 --server.port=61277 --server.headless=true --server.fileWatcherType=none --browser.gatherUsageStats=false.
Adresse 127.0.0.1, port 61277, mode headless. Démarrage HTTP :
1.102 s, sans assimiler ce temps à un rendu complet UI.
GET / : HTTP 200, 7863 octets.
GET /_stcore/health : HTTP 200, corps `ok`.
Le seul serveur créé ici est arrêté : PID absent et port fermé, vérifiés réellement.
Arrêt du sous-processus possédé via terminate ; code Windows 1,
sans prétendre à un code de sortie applicatif normal. Aucun serveur externe exposé.

## G. Tests et cohérence

```text
221 passed in 21.89s
206 anciens tests + 15 nouveaux ; zéro échec, aucun skip/xfail.
pip check : No broken requirements found.
```

Commandes et sorties complètes dans [application_validation.json](application_validation.json).
Audit dataset permanent : PASS, avec les quatre réserves documentaires historiques.
Les AppTest couvrent navigation native, prédiction, humidité, avertissements,
réinitialisation, filtres vides, sélection de partition et divergence synthétique.

## H. Intégrité et fichiers

141 fichiers antérieurs protégés identiques par SHA-256 : modèles, préprocesseurs,
données, frontières, sources, anciens tests, notebooks et résultats scientifiques.
146 versions applicatives et les 21 règles permanentes conservées. README et seul
périmètre AGENTS actualisés. Aucun commit, distant ou fichier de secrets créé.
Les nouveaux fichiers sont suivables par Git. Nettoyage final consigné dans le JSON.

## I. Limitations et démarrage

Sous-estimation fréquente, surtout aux pointes ; météo extrême très peu représentée.
Portée historique Washington D.C. 2011–2012, sans garantie ailleurs. Les séries
résiduelles détaillées de train/validation ne sont pas inventées : leur absence
est indiquée. Les ressources de l'application sont locales, sans service cloud.

```powershell
.\.venv\Scripts\python.exe -m streamlit run application/app.py
```

Arrêt après la phase 8. La seule validation restante est l'inspection visuelle
desktop/mobile lorsque le navigateur est contrôlable. Scenario Comparison, 24h
Forecast, animations définitives et soutenance ne sont pas commencés.

Nettoyage final : PASS. Seuls les temporaires de cette phase ont été supprimés.
Les 141 empreintes protégées et 146 versions verrouillées sont revérifiées.
Le port du serveur créé pour la validation reste fermé. Statut global PARTIAL
inchangé : revue visuelle desktop/mobile non exécutée, sans capture fabriquée.
