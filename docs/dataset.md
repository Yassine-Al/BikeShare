# Acquisition du dataset officiel — étape 1.1

## Provenance et attribution

**Bike Sharing Dataset**, identifiant UCI **275**. Auteurs de l'article associé :
**Hadi Fanaee-T et João Gama** ; la page UCI identifie Hadi Fanaee-T comme créateur.

- [Page officielle UCI](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset).
- [Archive ZIP officielle](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip).
- [DOI du dataset : 10.24432/C5W894](https://doi.org/10.24432/C5W894).
- Licence vérifiée sur la page UCI : [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Attribuer les auteurs et la source, fournir le lien de licence et indiquer les
modifications éventuelles. À cette étape, **aucune modification des sources**.
Citation dataset proposée par UCI : Fanaee-T, H. (2013). Bike Sharing [Dataset].
UCI Machine Learning Repository. DOI : 10.24432/C5W894.
Le Readme officiel demande aussi de citer : Fanaee-T, Hadi, et Gama, João (2013),
« Event labeling combining ensemble detectors and background knowledge »,
Progress in Artificial Intelligence, DOI : 10.1007/s13748-013-0040-3.

Selon le Readme fourni, les données concernent Capital Bikeshare à Washington
D.C., États-Unis, en **2011–2012**, agrégées par heure et par jour, avec des
informations météorologiques provenant de Freemeteo. Cette période historique et
cette localisation limitent leur représentativité pour une autre époque ou ville ;
aucune généralisation n'est démontrée à ce stade.

## Téléchargement et fichiers conservés

```powershell
.\.venv\Scripts\python.exe scripts/download_dataset.py
```

Le script trouve la racine depuis son propre emplacement ; il fonctionne aussi
si le répertoire courant diffère. Il utilise uniquement la bibliothèque standard
(urllib, pathlib, zipfile, hashlib, csv, json et utilitaires standard), un timeout
de 60 secondes et la validation HTTPS/SSL par défaut. Aucun paquet installé.

Téléchargement observé : **2026-12-15T23:48:44.339931+00:00**, UTC ; **HTTP 200**,
URL finale officielle inchangée. L'archive est d'abord téléchargée dans un dossier
temporaire, puis validée avant conservation.

| Fichier relatif | Octets | SHA-256 calculé localement |
| --- | ---: | --- |
| `data/raw/bike-sharing-dataset.zip` | 279992 | `b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401` |
| `data/raw/hour.csv` | 1156736 | `e03de4ee4ef4dc376ac6e04bf829673c6269e8eba5c60fa121640fa2f829504f` |
| `data/raw/day.csv` | 57569 | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` |
| `data/raw/Readme.txt` | 5607 | `b92c8628622948bf0828c43a1b315d1517c3d7fd63654730d0dea379b8e88175` |

Ces empreintes sont des **calculs locaux**, pas des empreintes signées ou publiées
par UCI. Aucune empreinte officielle n'a été trouvée sur la page consultée. Elles
permettent de détecter les modifications locales et d'identifier cet instantané ;
la provenance du téléchargement repose sur l'URL officielle et HTTPS.

Le fichier généré `data/raw/dataset_metadata.json` consigne provenance, auteurs,
licence, instant UTC, réseau, tailles, SHA-256, membres ZIP, dimensions et en-têtes.
Il n'est pas un fichier contenu dans l'archive ; son propre SHA-256 n'est pas
inclus dans lui-même. Aucun chemin personnel n'y est enregistré.

```text
data/
├── raw/
│   ├── .gitkeep
│   ├── bike-sharing-dataset.zip
│   ├── hour.csv
│   ├── day.csv
│   ├── Readme.txt
│   └── dataset_metadata.json
└── processed/
    └── .gitkeep
```

## Contrôles élémentaires exécutés

ZIP valide et CRC de tous les membres : **PASS**. Membres réellement présents :
`Readme.txt`, `day.csv`, `hour.csv`. Les trois fichiers sont non vides et leurs
octets correspondent exactement aux octets décompressés du ZIP. Le script rejette
les chemins absolus, traversées `..`, chemins Windows dangereux et liens
symboliques ZIP ; il n'extrait que les trois noms autorisés. Il refuse de remplacer
une source préexistante différente et renvoie un code non nul en cas d'erreur.

Une seconde exécution réelle a revalidé les fichiers sans réseau et sans modifier
leurs octets ni leurs dates de modification. Les métadonnées ont ensuite été
complétées pour préciser l'écart de comptage UCI, sans toucher aux sources.

| CSV | Observations hors en-tête | Colonnes | Rôle |
| --- | ---: | ---: | --- |
| hour.csv | 17 379 | 17 | Dataset principal |
| day.csv | 731 | 16 | Référence complémentaire uniquement |

Comptages obtenus avec `csv.reader`, lecture UTF-8 et contrôle de la largeur de
chaque enregistrement, sans nettoyage ni réécriture. En-tête réel de hour.csv,
identique à la référence demandée :

```text
instant,dteday,season,yr,mnth,hr,holiday,weekday,workingday,weathersit,temp,atemp,hum,windspeed,casual,registered,cnt
```

### Écart de métadonnées UCI

La page UCI affiche **17 389 instances**, soit 10 de plus que le CSV horaire.
Le **Readme inclus dans l'archive officielle annonce explicitement 17 379 heures
et 731 jours**, conformément aux comptages locaux. L'écart est donc situé dans
la présentation du nombre d'instances sur la page UCI ; les vérifications ZIP,
CRC et octets excluent une perte lors de notre extraction. La cause éditoriale
précise n'est pas documentée par la source consultée. Aucune ligne n'a été ajoutée
ou supprimée. Les « 13 features » de la page UCI ne désignent pas les 17 colonnes
physiques du CSV ; les rôles détaillés seront étudiés ultérieurement.

## Conservation et gestion Git

Conserver le ZIP original et les trois fichiers extraits inchangés. Ne pas
normaliser les fins de ligne, nettoyer, normaliser ou réenregistrer les CSV.
`hour.csv` sera utilisé lors des étapes autorisées ; `day.csv` n'est pas utilisé
pour entraîner un modèle à cette étape. `data/processed` ne contient que `.gitkeep`.

La configuration `.gitignore` actuelle **n'exclut ni les deux CSV, ni le ZIP, ni
Readme.txt, ni dataset_metadata.json** : ils peuvent être suivis localement par
Git, tout comme le script, les tests et cette documentation. Aucun ajout à l'index,
commit, dépôt distant ou publication n'a été effectué. Le partage éventuel
nécessitera une instruction explicite et le maintien de l'attribution CC BY 4.0.
Depuis l’étape 1.2, `.gitattributes` applique `-text` aux quatre sources
originales et interdit leur conversion de fins de ligne par Git. Les attributs ont
été vérifiés sans ajout à l’index ni changement de `core.autocrlf`. Aucun checkout
sur une autre machine n’a été testé ; contrôler les copies avec les empreintes.

## Validation du script et de l'environnement

Les 14 nouveaux tests utilisent exclusivement des ZIP fictifs temporaires et un
réseau simulé. Ils couvrent ZIP valide/invalide, SHA-256 connu, extraction limitée,
cinq formes de chemins dangereux, fichier manquant, octets conservés, conflit
préexistant, corruption CRC et seconde exécution sans téléchargement.

Le premier lancement a rencontré 14 erreurs de préparation : le bac à sable
refusait l'accès au dossier temporaire utilisateur de pytest et à son cache
préexistant. La correction porte uniquement sur leurs emplacements, sans modifier
les assertions : options `--basetemp` et `cache_dir` dirigées vers un dossier
temporaire dédié sous `.venv`. Les 14 tests ont alors réussi.

Les 25 tests précédents ont aussi été relancés, avec MiKTeX ajouté uniquement au
PATH du processus. Commande complète de validation globale :

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.step11-validation/all-tests-tmp -o cache_dir=.venv/.step11-validation/all-tests-cache
.\.venv\Scripts\python.exe -m pip check
```

Les chemins temporaires ci-dessus désignent les dossiers dédiés créés pour cette
validation, supprimés après contrôle. Pour relancer, choisir un nouveau dossier
temporaire disponible. Les 146 versions applicatives et pip sont inchangés ; les
deux fichiers requirements et les anciens tests sont inchangés.

Sortie complète de pytest :

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.step11-validation\all-tests-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 39 items

tests/test_download_dataset.py::test_valid_zip PASSED                    [  2%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [  5%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [  7%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 10%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 12%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 15%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 17%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 20%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 23%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 25%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 28%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 30%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 33%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 35%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 38%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 41%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 43%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 46%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 48%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 51%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 53%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 56%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 58%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 61%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 64%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 66%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 69%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 71%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 74%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 76%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 79%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 82%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 84%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 87%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 89%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 92%]
tests/test_manim_environment.py::test_video_components PASSED            [ 94%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 97%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================= 39 passed in 4.36s ==============================
```

Sortie complète de pip check :

```text
No broken requirements found.
```

Le nettoyage a rencontré des refus d'accès entre les caches créés dans et hors
bac à sable. Chaque cache temporaire a été supprimé dans son contexte de création,
après vérification des chemins et de l'absence de liens, sans changer les droits
Windows. Le dossier temporaire de l'étape et le script de préparation ont été
supprimés ; les sources brutes et les `.gitkeep` sont conservés.

**Conclusion historique de l'étape 1.1 : PASS.** Aucun prétraitement, analyse exploratoire, séparation,
notebook académique, modèle ou page Streamlit métier n'a été commencé.
À la clôture de l'étape 1.1, l'étape 1.2 attendait une validation explicite.
Son exécution autorisée et ses résultats actuels sont documentés ci-dessous.

## Inspection de qualité — étape 1.2

Audit UTC : **2026-12-16T00:05:42.699439+00:00**.
Statut technique : **PASS**. Qualité des données : **utilisable avec réserves**.

```powershell
.\.venv\Scripts\python.exe scripts/inspect_dataset.py
```

Le module `src/data_inspection.py` charge les CSV en lecture seule, conserve les
chaînes brutes pour le diagnostic et réalise ses conversions uniquement en
mémoire. Le script identifie la racine depuis son emplacement, vérifie les cinq
empreintes avant/après et réussit également depuis un autre répertoire. Aucun
téléchargement, prétraitement ou EDA n'est réalisé.

### Résultats observés

- hour.csv : **17 379 × 17** ; day.csv : **731 × 16**.
- Types : entiers `int64`, quatre variables normalisées `float64`, dates `str`
  validées en mémoire. Ordre et noms des colonnes conformes, aucune colonne
  dupliquée, vide ou constante, aucune ligne mal formée ou caractère inattendu.
- Pour chaque colonne des deux fichiers : zéro valeur manquante (0 %), zéro
  chaîne vide, espace seul ou marqueur textuel ; aucune valeur non numérique,
  infinie ou hors domaine. Les zéros valides ne sont pas traités comme absents.
- Aucun doublon exact, d'identifiant ou temporel. Dates, années, mois, weekday
  et workingday cohérents sur toutes les observations. La convention vérifiée
  est dimanche=0, samedi=6 ; elle est déduite des dates et non supposée comme
  explicitement détaillée dans le Readme.
- Timestamps horaires : **2011-01-01 00:00 → 2012-12-31 23:00**, chronologiques,
  **17 379 uniques**. Les 731 dates et le 29 février 2012 sont présents.
- Grille théorique naïve : **17 544 heures**, **165 créneaux absents**,
  **655 jours de 24 heures**, **76 jours incomplets**, aucun jour au-delà de
  24 observations. Le fichier journalier couvre les 731 dates sans trou.
- `cnt = casual + registered` et workingday : **100 % de conformité** dans
  les deux fichiers, aucune incohérence. L'utilisation des composantes de cnt
  comme entrées futures créerait une fuite ; aucune sélection n'est réalisée ici.
- Comparaison horaire/journalière : **731 dates communes**, aucune date exclusive,
  **731 sommes identiques pour chacun des trois compteurs**, écart maximal nul.
- **71 tests réussis** (39 anciens + 32 nouveaux), aucun échec ni avertissement
  dans la suite finale ; pip check sans conflit. Dépendances et requirements
  inchangés. Les nouveaux tests utilisent uniquement des données fictives.

### Réserves et décisions futures

Les 165 absences de la grille naïve ne sont pas assimilées à zéro location et ne
sont pas imputées. Aucun fuseau ou décalage UTC n'est fourni par ligne : le lien
éventuel avec les changements d'heure reste indéterminé. Il faudra décider de la
politique temporelle et du traitement des lacunes avant une phase de préparation.

Le Readme décrit season comme 1=printemps, 2=été, 3=automne, 4=hiver, alors que
la [page UCI](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset) indique 1=hiver,
2=printemps, 3=été, 4=automne. Les codes numériques sont valides ; aucun libellé
n'a été choisi arbitrairement. Les descriptions des températures diffèrent aussi :
Readme (division par 41 et 50) contre page UCI (normalisation avec minimums -8/-16
et maximums 39/50 pour l'horaire). Aucun retour en unités physiques n'a été fait.
Le contrôle numérique [0,1] ne résout pas cette divergence documentaire.

Les constats comprennent **4 WARNING et 2 INFO**, aucun ERROR ou CRITICAL.
Les warnings concernent la couverture temporelle, les deux divergences de
documentation et le fuseau non renseigné. Les infos concernent le risque de fuite
de cible et l'écart d'instances UCI déjà documenté à l'étape 1.1. Aucun extrême
valide n'a été étiqueté automatiquement comme anomalie.

### Rapports permanents et protection des sources

- [data_quality_report.json](../reports/data_quality_report.json) : contrôles,
  types, domaines, NA par colonne, exemples, timestamps absents, comparaisons,
  recommandations, preuves d'intégrité et résultats des tests.
- [data_quality_report.md](../reports/data_quality_report.md) : rapport détaillé
  avec les cinq premières/dernières lignes et les sorties complètes des tests.
- [missing_hours.csv](../reports/missing_hours.csv) : **165 lignes de diagnostic**,
  avec timestamp, dteday et hr ; ce fichier n'est pas un dataset transformé.

`.gitattributes` contient quatre règles ciblées `/data/raw/... -text`, contrôlées
avec `git check-attr`. Aucun changement de `core.autocrlf`, aucun ajout à l'index,
commit ou dépôt distant. Les cinq fichiers bruts restent identiques octet par
octet à l'état précédant l'inspection. `data/processed` contient seulement son
`.gitkeep`. Aucun notebook, modèle, graphique EDA ou écran métier n'a été créé.

À la clôture de l’étape 1.2, l’étape 1.3 attendait une validation. Son exécution autorisée est documentée ci-dessous.

## Compréhension des variables — étape 1.3

**PASS**, consultation le 16 décembre 2026 (Africa/Casablanca).
Voir [data_dictionary.md](data_dictionary.md), [data_dictionary.json](data_dictionary.json)
et [data_conventions.md](data_conventions.md).

```powershell
.\.venv\Scripts\python.exe scripts/validate_data_dictionary.py
```

Les 17 fiches bilingues distinguent types informatiques et sémantiques, domaines
observés/documentés, exemples réels, disponibilités hypothétiques, risques de fuite
et traitements futurs non exécutés. Les codes calendaires sont vérifiés sur les
dates ; les jours fériés restent ceux de Washington D.C., pas du Maroc. Le
calendrier historique DCHR n’a pas été revalidé indépendamment.

Pour chaque année 2011 et 2012, les transitions season apparaissent les 21 mars,
21 juin, 23 septembre et 21 décembre. La correspondance UCI est empiriquement plus
cohérente, sans confirmation d’un erratum officiel ; les libellés neutres Season
1–4 sont proposés. Les deux descriptions sont conservées côte à côte.

Les formules temp/atemp se contredisent ; l’inversion Celsius n’est pas suffisamment
confirmée, notamment pour day.csv. L’échelle normalisée reste la référence. La
division de hum par 100 et de windspeed par 67 est documentée ; l’unité physique
du vent reste null. Les quatre catégories météo sont présentes dans hour.csv ;
la catégorie 4 compte trois heures et aucune journée. Aucun effet sur cnt calculé.

cnt représente les locations réalisées, pas directement la demande non satisfaite.
La régression produira une estimation continue ; arrondi et traitement des
prédictions négatives seront définis plus tard. casual et registered restent
exclus du modèle principal par la règle permanente, sans sélection des autres
features. Les 165 créneaux absents ne prouvent pas zéro location : proposition
future de conserver les lignes existantes sans ajout artificiel, non implémentée.

Le DOI du dataset est confirmé sur UCI, mais sa résolution directe a échoué avec
l’outil de recherche. L’article associé n’a été consulté qu’en aperçu et ne permet
pas ici de résoudre les formules météo. Sources, dates et limitations d’accès sont
explicites dans le dictionnaire.

**105 tests réussis** (71 anciens + 34 nouveaux), aucun conflit pip. Validateur
réel exécuté depuis deux répertoires, code 0. Les données brutes, rapports de
qualité, requirements et versions sont inchangés. Aucun traitement exécuté et
aucun commit ou dépôt distant. À la clôture de l’étape 1.3, l’étape 1.4 attendait une validation ; sa conception autorisée est décrite ci-dessous.

## Features, cible et contrat — étape 1.4

**PASS**, 16 décembre 2026 (Africa/Casablanca). Voir
[feature_spec.json](../config/feature_spec.json), [feature_selection.md](feature_selection.md)
et [prediction_contract.md](prediction_contract.md).

```powershell
.\.venv\Scripts\python.exe scripts/validate_feature_spec.py
```

La partition couvre exactement les 17 variables, sans recouvrement : baseline
season/hr/workingday/weathersit/temp/hum/windspeed ; candidates mnth/holiday/weekday/
atemp ; exclues instant/yr/casual/registered ; contexte dteday ; cible cnt.
yr est exclue par conception, pas comme fuite intrinsèque, avec une perte possible
d’information de tendance annuelle. Les deux compteurs composants sont des fuites
directes ; les totaux réels de day.csv ne deviendront pas des features horaires.

Les choix sont fondés sur les définitions, sans corrélation globale ou preuve de
pertinence statistique. Train/validation confirmeront les candidates. Protocole
chronologique prévu environ 70/15/15, toutes les observations existantes d’une date
dans un seul ensemble même si le jour est incomplet ; aucune coupure calculée.
EDA de la cible sur train, choix sur validation, test final protégé. Paramètres
apprenables ajustés sur train exclusivement et même preprocessing en application.

V1 conserve hr numérique, workingday binaire, season/weathersit catégoriels et la
météo normalisée source. V2 étudiera progressivement encodages, interactions et
candidates, en restant linéaire en coefficients et NumPy from scratch. Aucun
encodage, coefficient, modèle ou paramètre de preprocessing créé.

Contrat de sept entrées sources stables, typées et normalisées ; refus des valeurs
manquantes, hors domaine et catégories inconnues. Une catégorie connue absente
de train sera refusée avec avertissement tant qu’une autre politique n’est pas
validée ; une catégorie rare présente dans train porte un avertissement de faible
support. Aucun apprentissage revendiqué pour la catégorie météo 4 sans support.

Sortie brute continue en locations/heure, version d’artefact future, éventuels
résultats non négatifs/arrondis différés ; métriques brutes et post-traitées à
distinguer. Aucune probabilité ou incertitude non calculée promise. La météo
historique définit une évaluation conditionnelle, pas une prévision météo complète.

Les normalisations d’origine, codes season et heures naïves sont conservés : pas
de Celsius ou unité du vent arbitraire, pas de DST inventé ni d’heures ajoutées.
**153 tests réussis** (105 anciens + 48 nouveaux), pip check sans conflit. Les cinq
sources, anciens rapports/dictionnaires, requirements et versions sont inchangés.
Aucun traitement, EDA, découpage, modèle, notebook, métrique de performance du
projet ou application créé. Ces résultats décrivent la clôture historique de 1.4.

## Validation globale et clôture — étape 1.5

**PASS**, 16 décembre 2026 (Africa/Casablanca). La phase 1 est terminée :
acquisition et intégrité (1.1), inspection/qualité (1.2), dictionnaire/conventions
(1.3), conception des features et du contrat (1.4), puis audit global (1.5).

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

Les cinq empreintes fixes, CRC et octets extraits sont revérifiés. Les diagnostics
de qualité sont recalculés en mémoire et comparés au rapport 1.2 sans le réécrire ;
les 165 timestamps correspondent exactement à `reports/missing_hours.csv`.
Les validateurs du dictionnaire et des features sont réutilisés. L'audit global
est hors ligne, indépendant du répertoire courant et sans écriture par défaut.
Pytest, pip check et Git sont des contrôles séparés. **162 tests réussis**,
dont les 153 précédents et 9 tests d'intégration nouveaux ; aucun conflit pip.

Voir [la synthèse de phase 1](../reports/phase_1_validation.md) et
[le rapport JSON](../reports/phase_1_validation.json) pour les commandes, résultats,
empreintes protégées et limites de vérification. Les anciens rapports et tests,
les cinq fichiers bruts et les 146 versions applicatives sont préservés.

La qualité reste **utilisable avec réserves** : quatre WARNING et deux INFO,
aucune ERROR/CRITICAL. Conserver les ambiguïtés saison/températures, l'unité du
vent inconnue, le fuseau non fourni et la rareté de weathersit=4 (trois heures).
Aucune généralisation ou pertinence statistique des features n'est démontrée.

La phase 2 attend l'autorisation de l'utilisateur. Elle commencera par fixer des
frontières chronologiques environ 70/15/15 sans cnt, entre dates entières, dans
une configuration reproductible avant l'EDA guidant le modèle. Cette EDA sera
limitée à train ; validation pour les comparaisons et test pour l'évaluation
finale. Le découpage physique et le preprocessing sont prévus en phase 3.
Aucune frontière, partition, transformation, EDA ou application métier créée ici.
