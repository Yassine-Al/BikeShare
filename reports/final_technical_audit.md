# Audit technique final — BikeShare Demand AI

Validation du 16 décembre 2026. Preuves, empreintes et sorties complètes des
commandes : [rapport JSON](final_technical_audit.json).

## A. Statut global

**PARTIAL global ; PASS scientifique, technique et documentaire.**
Le notebook est exécuté et les 258 tests réussissent. La revue Chrome réelle
est substantielle mais interrompue : la matrice exhaustive pages/états/viewports,
le parcours clavier complet et l'origine des messages console restent ouverts.
Ce statut ne correspond pas à un échec de calcul ni à une exception Streamlit.

Windows x64, Python 3.13.15, pip 26.2.1 ; interpréteur `.venv/Scripts/python.exe`.
Aucune bibliothèque installée, supprimée ou mise à jour pendant cet audit.

## B. Audit scientifique

Sources officielles : **17 379 × 17**, dictionnaire et qualité contrôlés ;
quatre avertissements documentés. Séparation chronologique **12 163 / 2 616 /
2 600** observations train/validation/test ; transformations ajustées sur train.
Sept variables sources, `casual` et `registered` exclues. V1 : 11 features /
12 paramètres ; V2 : 56 / 57, biais séparé. Régression NumPy et gradients manuels,
MSE sans facteur 1/2. V2 sélectionné sur validation avant le test, sans refit.

| Résultat test archivé | MAE | RMSE | R² |
|---|---:|---:|---:|
| Mean Baseline, brute | 168.3212744515207 | 227.00002464520517 | -0.12241005889591627 |
| V1, brute | 131.5238452878373 | 197.22862448619074 | 0.1526952653970436 |
| V2, brute | 101.12405954646 | 139.85555386994167 | 0.5739513667051732 |
| V2, max(0, brute) | 98.56381924102361 | 139.2983560360 | 0.5773394406170402 |

Réduction de MAE brute par rapport à Mean Baseline : **39.92199745636705 %**.
MSE brute V2 : **19559.575948268153**. R² n'est pas un taux de prédictions correctes.
Les 282 sorties brutes négatives restent documentées ; arrondi réservé à l'affichage.
Cohérence des artefacts, prédictions archivées, registre et services contrôlée.
**188 fichiers protégés inchangés par SHA-256**, dont les cinq notebooks
intermédiaires et vidéos. Aucun entraînement BikeShare ni nouvelle campagne test.

## C. Validation Streamlit et UI/UX

**PASS fonctionnel ; PARTIAL visuel.** Démo démarrée lors de la refonte et
réutilisée : **http://127.0.0.1:63970/**. Huit routes et l'endpoint de santé
répondent HTTP 200, santé `ok`, sans traceback Python serveur. Ces réponses
valident la coque HTTP ; AppTest contrôle séparément l'exécution des pages.

Navigation, filtres/exports, prédiction, scénarios, Simple/Advanced 24 h,
métriques, invalidation des résultats, simulateur et sélection vidéo sont testés.
Les sorties restent cohérentes : observation train 26.095724856285692,
Rainy/Sunny 383.0844085754328 / 156.01055177281077 ; Morning rush hour
4889.119734155269, pointe 17 h. Le total UI par défaut 4145.055030908656
correspond à des conditions différentes, sans contradiction.

Preuves natives antérieures réutilisées : huit pages desktop et premiers écrans
des huit pages mobiles, How It Works dans quatre viewports, deux exports
réellement téléchargés puis relus, démarrage du lecteur. **23 captures originales,
six copies sélectionnées** ; aucun screenshot fabriqué. Zéro nouvelle action
navigateur pendant cet audit. La lecture du début du clip est distinguée du
décodage intégral, contrôlé séparément.

Voir [audit UI/UX](ui_ux_audit.md), [preuves](ui_ux_validation.json) et
[contrôles visuels restants](../docs/user_guide.md#validation-visuelle).

## D. Notebook académique final

[Notebook principal](../notebooks/BikeShare_Demand_AI.ipynb) : **8 parties,
23 sections numérotées, 45 cellules, 21 cellules de code sans erreur**,
compteurs consécutifs 1 à 21, kernel explicite `bikeshare-demand`.
Dataset/EDA, preprocessing, formules LaTeX, véritable code de
`LinearRegressionScratch` avec initialisation, résultats archivés, comparaison
sklearn, métriques, démonstrations et références sont intégrés.

Un seul appel `fit` sur **21 points synthétiques** ; aucun modèle BikeShare
réentraîné. Douze images matricielles et cinq SVG sont intégrés aux sorties,
dont deux captures réelles de l'application. Le reçu concorde avec les artefacts.
Les cinq notebooks intermédiaires sont conservés ; identités des étudiants à remplir.

## E. Documentation et schémas

README, [architecture](../docs/architecture.md), [guide](../docs/user_guide.md) et
[reproductibilité](../docs/reproducibility.md) actualisés. Les cinq schémas SVG
existants sont conservés et leur XML contrôlé : pipeline, preprocessing, gradient,
inférence, application. L'inspection visuelle antérieure est réutilisée.
Procédures relatives, audit sans entraînement distingué de la reproduction
volontaire, MiKTeX/PATH et limites Windows du lock documentés. Aucune installation
complète sur un autre ordinateur n'est déclarée testée.

## F. Ressources Canva et Manim

[Index des 16 fichiers](../presentation/assets_index.md) : logo et icône,
six figures scientifiques, deux schémas et six captures desktop **1707 × 1067**.
Origines et empreintes enregistrées ; copies byte-identiques. Les extensions de
22 captures natives sont corrigées de `.png` vers `.jpg` selon leur signature,
sans réencodage ; deux vues intermédiaires sont nommées explicitement.

Les tests décodent les quatre clips ; la compilation est aussi décodée intégralement :

| Vidéo | Résolution / FPS | Durée | Images |
|---|---|---:|---:|
| Régression | 1920 × 1080 / 30 | 20 s | 600 |
| MSE | 1920 × 1080 / 30 | 25 s | 750 |
| Gradient | 1920 × 1080 / 30 | 35 s | 1050 |
| Convergence réelle | 1920 × 1080 / 30 | 30 s | 900 |
| Compilation | 1920 × 1080 / 30 | 110 s | 3300 |

Compilation : **5 406 089 octets**, H.264. Vidéos inchangées, aucun rendu Full HD
relancé, aucune présentation Canva/PowerPoint, montage ou archive finale créé.

## G. Résultats des tests

Toutes les commandes utilisent `.venv/Scripts/python.exe`. Sorties complètes
stdout/stderr et codes de retour dans le JSON.

| Vérification | Commande / méthode exécutée | Résultat | Statut |
|---|---|---|---|
| Notebook | `-m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand --KernelManager.ip=127.0.0.1 --ExecutePreprocessor.timeout=180 notebooks/BikeShare_Demand_AI.ipynb` | Code 0 ; 21 cellules sans erreur | PASS |
| Dataset | `scripts/validate_dataset_phase.py` | Code 0 ; neuf groupes PASS, quatre WARNING documentés | PASS |
| Suite complète | `-m pytest tests -v` avec basetemp/cache isolés | **258 passed in 33.72s** ; 0 fail/skip/xfail | PASS |
| Dépendances | `-m pip check` | **No broken requirements found.** | PASS |
| Versions | `importlib.metadata`, requirements et snapshot | 12 directes, 146 pins, 147 distributions avec pip inchangées | PASS |
| Intégrité | SHA-256 avant/après | 188 fichiers protégés identiques | PASS |
| HTTP local | Huit routes et `/_stcore/health` | Neuf HTTP 200 | PASS |
| Vidéos | PyAV, tests et compilation | Cinq vidéos entièrement lisibles | PASS |
| Git | `rev-parse --show-toplevel`, `remote -v`, `rev-list --all --count`, `diff --cached --name-only` | Racine correcte, aucun remote, 0 commit, index vide | PASS |
| Secrets/chemins | Scan ciblé de 81 sources, `.env`, chemins application | Aucune correspondance ; contrôle heuristique | PASS |
| Revue visuelle exhaustive | Preuves natives antérieures | Matrice complète et origine console non validées | PARTIAL |

Les 250 cas historiques et huit cas UI sont conservés. Aucun test ajouté,
supprimé, désactivé ou modifié pendant cet audit. Les 258 cas détaillés sont dans
le JSON ; seul le résumé de pytest est reproduit ici.

## H. Corrections réalisées

- `AGENTS.md` : seul le périmètre adapté ; 21 règles permanentes identiques.
- Notebook principal : huit parties, initialisation et code essentiel complet,
  définitions des métriques, gain relatif, captures et texte UI actualisé.
- `README.md`, `docs/architecture.md`, `docs/user_guide.md`,
  `docs/reproducibility.md` : état réel, parcours et procédures à jour.
- `presentation/assets/`, `presentation/assets_index.md`, `reports/screenshots/` :
  captures réelles sélectionnées, extensions corrigées et provenance.
- `reports/ui_ux_audit.md`, `reports/ui_ux_validation.json` : finalisation des
  preuves acquises lors de la refonte interrompue.
- Les deux rapports `final_technical_audit.*` : synthèse et preuves permanentes.

Manifeste détaillé des fichiers et nettoyage dans le JSON. Aucun fichier métier,
service scientifique, dépendance ou vidéo modifié pendant cette finalisation.

## I. Problèmes et limitations

L'indisponibilité initiale du navigateur a été dépassée par une revue native
autorisée. Un refus de réassociation automatique confondant deux fenêtres a été
résolu par un nouvel inventaire, sans contournement. Revue ensuite arrêtée par
Échap physique utilisateur ; aucune action UI ultérieure ni retour final à Overview
affirmé. Captures intermédiaires/masquées exclues de la sélection de présentation.

Dix erreurs de messagerie asynchrone et une intervention de chargement de police
ont été observées dans le profil Chrome : origine non isolée, pas présentées
comme corrigées. Une notification IDM a masqué une capture ; licence non modifiée.
L'émulation DevTools ne constitue pas un essai sur téléphone physique.

Nbconvert émet les avertissements Windows Proactor/ZMQ et transport TCP sans
chiffrement ; kernel limité explicitement à **127.0.0.1**, sans changement de
sécurité globale. Un échappement LaTeX du générateur temporaire a été corrigé
avant l'exécution ; aucune cellule finale en erreur. Scan de secrets heuristique.

Le nettoyage a rencontré les droits distincts des caches créés dans les contextes
standard et élevé. Chaque groupe a été supprimé dans son contexte après contrôle
des chemins ; les deux dossiers temporaires sont absents. Une première commande
de nettoyage contenait une apostrophe typographique rejetée par PowerShell ; elle
a été corrigée avant exécution, sans suppression hors périmètre.

Limites scientifiques maintenues : une ville en 2011–2012, sous-estimation des
pointes, météo 4 rare, pas d'intervalle de confiance validé, scénarios non causaux,
estimation journalière conditionnelle. Aucun résultat expérimental inventé.

## J. Préparation à la livraison

Socle technique, résultats verrouillés, notebook exécuté, documentation et
ressources prêts pour revue académique. Restent les contrôles visuels signalés,
les identités des quatre membres puis Canva, vidéo de dix minutes et archive.

La seule démo créée lors de la refonte reste disponible (launcher **33024**,
worker **30136**) ; processus utilisateur préexistants conservés. L'inventaire
après exécution ne montre aucun kernel temporaire de cet audit. Nettoyage des
fichiers de travail après transfert des preuves ; exports du navigateur hors
projet conservés. Détails vérifiés et état du nettoyage dans le JSON.

Historique : le précédent audit était PARTIAL faute de revue visuelle. Les preuves
natives acquises remplacent cette limitation générale par les limites précises
ci-dessus ; le JSON conserve l'empreinte et l'état précédents.

**Arrêt après audit et documentation, sans présentation, montage ou archivage.**
