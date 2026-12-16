# Audit UI/UX — BikeShare Demand AI

## Audit initial — 16 décembre 2026, avant modification

Preuves : lecture des huit pages, composants, services, thème et rapports des
phases 8, 9 et 11–12 ; AppTest réel : **29 passed in 12.78s** sur les deux suites
application/advanced_features existantes. Les six pages initiales et les deux
pages avancées ont été exécutées, ainsi que soumission, filtres vides, presets,
copie, inversion, mode une variable, journées Simple/Advanced et erreurs.
Serveur réel sur 127.0.0.1:63970 : huit routes HTTP 200, santé HTTP 200 / ok.
Ces routes servent la coque Streamlit ; AppTest prouve séparément l'exécution UI.

Computer-use : inventaire browsers=[] et création d'un onglet dédié refusée,
« The browser access host is unavailable ». Aucun navigateur personnel utilisé.
Alternatives recherchées sans installation : Python playwright/selenium/pyppeteer
et Node playwright/@playwright/test/selenium-webdriver/puppeteer indisponibles
dans les chemins de résolution vérifiés. Aucun contournement entrepris.
**Aucune observation visuelle navigateur, capture BEFORE ou mesure responsive.**

| Priorité | Constat initial | Preuve | Action prévue |
|---|---|---|---|
| High | Résultat individuel conservé après édition non soumise, seul un texte le signale | Code du formulaire et état AppTest | Invalidation immédiate lors d'un changement de condition |
| High | Analytics génère neuf graphiques simultanément | Code et arbre AppTest | Navigation entre quatre analyses, calculs limités à la section active |
| Medium | Navigation plate de huit destinations | Code st.navigation | Trois groupes Explore / Predict / Understand |
| Medium | Explorer n'a pas de remise à zéro globale | Code et boutons AppTest | Reset et retour à la première page lors d'un filtre modifié |
| Medium | Sept contrôles sans sections sur les formulaires | Code | Sections communes calendrier / météo / environnement |
| Medium | How It Works ne présente aucune des vidéos finales | Code et arbre AppTest | Parcours pédagogique et lecteur local avec contrôles |
| Medium | Forecast expose une table large de conditions et sorties | Code | Résumé lisible, détails complets et CSV conservés |
| Low | Dictionnaire large et KPI peu hiérarchisés | Code | Recherche de variable, cartes et détail progressif |
| Low | Performance ne définit pas explicitement MSE | Code | Explications simples des quatre métriques |

Aucun défaut Critical établi. Aucune lenteur perceptible ni dégradation mobile
affirmée : ces points nécessitent un navigateur. La suite fonctionnelle initiale
réussit ; les limites scientifiques déjà documentées ne sont pas des défauts UI.


## A. Statut consolidé de la refonte

**PASS fonctionnel ; PARTIAL visuel/global.** Ce complément est écrit lors de
l’audit final à partir des commandes persistées et des observations réellement
effectuées. L’audit initial ci-dessus précède les modifications. Le navigateur
a ensuite été rendu accessible par autorisation explicite de la fenêtre BikeShare.

## B–D. Corrections réellement présentes dans les huit pages

| Page | Modification vérifiée par code, AppTest et captures disponibles |
|---|---|
| Overview | Hero et illustration locale corrigée, cartes authentiques, liens, split et pipeline |
| Data Explorer | Reset global, retour page 1 lors des filtres, recherche du dictionnaire et CSV train |
| Data Analytics | Quatre sections ; seulement 2 ou 3 graphiques construits à la fois, au lieu de 9 |
| Demand Prediction | Presets, trois sections compactes, résultat retiré si conditions modifiées, alertes et reset |
| Scenario Comparison | Contrôles partagés compacts, copie/inversion/une variable conservés, explication B−A et CSV |
| 24h Forecast | KPI continus, pointe sur courbe, table courte et détails complets, Simple/Advanced et CSV |
| Model Performance | Définitions MAE/MSE/RMSE/R², résultats figés et références conservés |
| How It Works | Pipeline interactif, simulateur synthétique et sélecteur de quatre vidéos locales sans autoplay |

Direction commune : thème navy/bleu/teal, cartes, sections, espacements, rayons
natifs, graphiques Plotly cohérents et navigation Explore / Predict / Understand.
Les styles propres n’utilisent pas de sélecteurs internes Streamlit fragiles.
Deux défauts réellement vus dans Chrome ont été corrigés : SVG inline invisible
(st.logo et image SVG encodée), puis champs trop verticaux (colonnes natives repliables).
Une icône séparée corrige le wordmark clair sur l’en-tête mobile clair.

## E. BEFORE / AFTER

Pas de BEFORE : accès initial indisponible. Les AFTER sont des captures réelles,
non fabriquées, dans screenshots/after/. Les octets natifs sont JPEG : leurs
extensions ont été corrigées en .jpg sans réencodage. Le PNG mobile natif
780×1688 représente 390×844 à DPR=2, avant la dernière correction de l’icône.
La capture de prédiction précède le compactage final ; noms explicites et exclusion
des ressources de soutenance. Les six captures sélectionnées sont indexées dans
../presentation/assets_index.md et copiées dans screenshots/presentation/.

## F. Parcours et erreurs

| Parcours | Preuve | Résultat |
|---|---|---|
| Overview → Explorer → Analytics | Chrome réel + AppTest | Navigation et reset observés ; filtres, pagination, recherche, état vide et CSV testés |
| Prédiction | Chrome + AppTest | Défaut : 431 affiché, 431,31 continu arrondi ; rareté, extrapolation, clipping, reset et résultat obsolète testés |
| Rainy / Sunny | Chrome + tests | 383 / 156 affichés ; −227,07 et −59,28 % ; copie/inversion/une variable vérifiées par AppTest |
| 24 h Simple / Advanced | Chrome + tests | Deux modes générés ; total par défaut 4145,055030908656, pointe 17 h ; éditeur invalide atomiquement refusé par AppTest |
| Performance → How It Works | Chrome + tests | Métriques/formules vues, lecteur démarré ; simulateur stable/divergent et quatre choix vidéo vérifiés par AppTest |
| Exports | Chrome puis pandas | Fichiers téléchargés réellement relus : 2 scénarios, 24 lignes horaires ; sorties continues préservées |

Le total du preset Morning rush hour, season=2, reste 4889,119734155269 : ce sont
des conditions différentes de la journée par défaut season=1, pas une régression.

## G. Desktop / mobile

Huit pages desktop ouvertes et premiers écrans des huit pages à 390×844.
How It Works aussi affiché à 768×1024, 1366×768 et 1920×1080 via Chrome DevTools.
Repli des cartes/formulaires et menu mobile observés ; aucun débordement global
visible sur les vues inspectées. Ce n’est ni un audit WCAG, ni une preuve pour
chaque état de chaque page. Captures de viewports avec DevTools identifiées comme telles.
Le contrôle clavier intégral et la matrice exhaustive restent non réalisés.

## H. Optimisations

Analytics ne construit que la section choisie. Données/modèles restent dans leurs
caches par empreintes, sans affaiblissement des contrôles d’intégrité. Réutilisation
des contrôles et invalidation des résultats, sans nouveau framework ni dépendance.
Aucune mesure de latence universelle ou de performance mobile n’est inventée.

## I. Tests

Baseline : 29 passed in 12.78s. Après refonte et dernières corrections :
**258 passed in 34.71s**, zéro échec ; `pip check` : `No broken requirements found.`
Les 250 cas de tests historiques et leurs intentions sont conservés,
avec 8 nouveaux cas UI. Le nouvel audit académique réexécute aussi la suite complète.

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

## J. Intégrité scientifique

Les services d’inférence, données, modèles, préprocesseurs, sources mathématiques,
rapports scientifiques et vidéos sont inchangés. Les sorties Rainy/Sunny et de
l’observation train archivée concordent exactement. Les 146 pins et 147
distributions avec pip sont conservés ; comparaison SHA-256 dans le JSON associé.

## K. Ressources Canva

16 ressources : wordmark et icône, six figures scientifiques inspectées, deux
schémas vectoriels, six captures desktop réelles. Index de provenance et rôle :
../presentation/assets_index.md. Aucun diaporama créé.

## L. Difficultés et limites

L’hôte navigateur a d’abord été indisponible. L’accès natif a ensuite été autorisé
par l’utilisateur. Une réassociation a été refusée automatiquement en confondant
les identifiants des deux fenêtres ; nouvel inventaire confirmant la fenêtre
BikeShare, puis accès accepté sans contournement ni nouvelle autorisation.
Une expiration du contrôle d’approbation du viewport a été suivie d’une vérification
d’état et d’une seule nouvelle tentative réussie. Les erreurs de géométrie ont
été traitées par actualisation des observations.

Le profil Chrome présente 10 erreurs de canal de messagerie asynchrone et une
intervention de chargement de police ; origine non isolée, sans les présenter
comme corrigées. Aucun traceback Python serveur ni exception AppTest observé.
Une notification de licence expirée IDM a masqué une partie d’une capture ; sa
configuration et sa licence n’ont pas été modifiées. Computer-use a été arrêté
par Échap physique utilisateur : aucun contrôle UI après ce signal. Retour final
à Overview et fermeture DevTools/plein écran non confirmés.

## M. Démonstration locale

Démo réellement démarrée le 16 décembre et réutilisée par l’audit final :
http://127.0.0.1:63970/ ; santé ok et huit routes HTTP 200. Les routes servent la
coque HTML ; AppTest vérifie séparément l’exécution des pages. Une seule instance
de démo a été créée pour cette tâche (launcher + worker Windows). L’instance et
le kernel utilisateur préexistants sont conservés, pas comptés comme nos validateurs.

```powershell
.\.venv\Scripts\python.exe -m streamlit run application/app.py --server.address=127.0.0.1 --server.port=63970
```

La démo existe déjà : ouvrir l’URL suffit ; ne pas lancer une deuxième instance
sur le même port. Si nécessaire, fermer DevTools avec F12 et quitter plein écran
avec F11 manuellement. Arrêt de la seule démo créée : arrêter ses PID identifiés
dans le rapport, sans arrêter les processus préexistants.
