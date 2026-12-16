# Environnement de développement

## Audit global de la phase 0 — étape 0.4, 15 décembre 2026 (UTC)

**PASS — phase 0 terminée.** Windows x64, Python 3.13.15, pip 26.2.1 et Git
2.55.0.windows.5. Le Python explicite `.venv/Scripts/python.exe` est isolé
(`include-system-site-packages = false`) ; `sys.prefix` diffère de
`sys.base_prefix`. Le Python source micromamba reste nécessaire, sans activation.
NumPy, Pandas et Matplotlib Agg fonctionnent aussi dans un nouveau processus
Python isolé, sans variables d'activation Conda/micromamba.

Les **146 versions applicatives** et pip sont identiques au verrou et à
l'inventaire précédent, soit 147 distributions installées. Aucune bibliothèque
n'a été installée, supprimée ou mise à jour. Les imports directs et toutes les
origines de distributions sont dans `.venv/Lib/site-packages`.

| Dépendance directe | Version auditée | Import et origine |
| --- | --- | --- |
| numpy | 2.5.5 | PASS |
| pandas | 3.1.2 | PASS |
| matplotlib | 3.11.2 | PASS |
| seaborn | 0.13.2 | PASS |
| scikit-learn | 1.9.1 | PASS |
| jupyterlab | 4.6.7 | PASS |
| ipykernel | 7.4.0 | PASS |
| nbconvert | 7.17.2 | PASS |
| streamlit | 1.68.0 | PASS |
| plotly | 7.2.0 | PASS |
| pytest | 9.2.0 | PASS |
| manim | 0.22.1 | PASS |

La résolution propre avec `pip install --dry-run --ignore-installed` et le verrou
a réussi pour 146 paquets via HTTPS PyPI. Options : `--only-binary=:all:
--no-binary=srt --no-cache-dir --isolated`. Il s'agit d'une **simulation**, sans
installation dans un nouvel environnement ni reproduction sur un autre ordinateur.
Le verrou sans hachages reste spécifique à la plateforme validée. Les commandes
complètes sont dans [quickstart.md](quickstart.md).

### Résultats exécutés

- JupyterLab 4.6.7 ; kernel `bikeshare-demand` trouvé sous `.venv/share/jupyter/` ;
  `kernel.json` pointe vers le Python du projet. Un notebook temporaire exécuté
  avec nbconvert a importé NumPy/Pandas, affiché sys.executable et validé une
  multiplication matricielle. Kernel arrêté ; aucun serveur Jupyter lancé.
- Streamlit 1.68.0 : application temporaire NumPy/Pandas/Plotly testée par AppTest,
  sans exception, avec tableau, graphique et métrique présents. Serveur lié à
  `127.0.0.1`, HTTP 200 et santé 200 `ok` ; arrêt gracieux, code 0, port fermé.
- MiKTeX 25.12, latex MiKTeX-pdfTeX 4.23, dvisvgm 3.4.3 : vérifiés dans un nouveau
  PowerShell sans profil. Ce processus hérite d'un PATH ancien ; le PATH
  utilisateur contient déjà MiKTeX, avec séparateur final. Ajout seulement
  temporaire au processus, aucune modification persistante. Une nouvelle session
  utilisateur Windows n'a pas été ouverte pour cet audit.
- Manim Community 0.22.1, renderer Cairo ; nouvelle compilation des trois MathTex
  dans un dossier de médias vierge avec `--disable_caching --no_latex_cleanup`.
  Trois DVI et trois SVG valides produits ; MP4 de 93 480 octets, 854 × 480,
  30 FPS, 8 s, 240 images entièrement décodées. Images à 1.5, 3.5 et 6 s inspectées :
  formules lisibles et cadrées. Les vidéos GeometryTest (150 images, 5 s) et
  RegressionPlotTest (210 images, 7 s) ont été entièrement décodées, sans rerendu.
  Cairo 1.18.6, Pango 1.58.2 et PyAV 19.0.2 fonctionnent.
- `python -m pytest tests -v` : **25 passed in 3.95s**, aucun échec, skip ou xfail.
  `python -m pip check`, avant et après les tests : **No broken requirements found.**
- Le script `scripts/check_environment.ps1` a réussi, y compris depuis un autre
  répertoire avec un PATH sans MiKTeX : racine retrouvée, ajout temporaire,
  pip check et 25 tests réussis, code 0. Le PATH du processus appelant est conservé.
- Git : racine correcte, aucun dépôt distant, aucun commit ni fichier indexé.
  `.venv`, caches, médias, `.env` et temporaires sont ignorés ; sources et nouveaux
  documents sont suivables. Les 13 `.gitkeep` et tous les dossiers attendus restent
  présents. Données, notebooks, modèles et application ne contiennent aucun
  développement métier. Les empreintes des 32 fichiers protégés, dont les anciens
  médias et segments, sont conservées. Les 21 règles AGENTS sont inchangées.

### Difficultés et précautions

Un filtre `Select-Object -First 1` interrompait le premier contrôle de version
LaTeX ; la capture complète a confirmé son code 0. Le séparateur final du PATH
MiKTeX doit être normalisé lors des comparaisons. Une erreur d'encodage du
transfert stdin PowerShell/Python a été corrigée avant validation du seul bloc
de périmètre AGENTS, puis les 21 règles ont été comparées à la sauvegarde.
Le bac à sable refusait l'écriture du cache Matplotlib utilisateur :
`MPLCONFIGDIR` a été dirigé vers le dossier temporaire des validations suivantes.
Le rappel AppTest `missing ScriptRunContext` en mode bare est non bloquant.
Les outils MiKTeX existants nécessitaient l'accès d'exécution hors bac à sable ;
aucun logiciel système, PATH persistant ou environnement source n'a été modifié.

Les fichiers et médias temporaires de cet audit ont été supprimés après contrôle ;
les rendus validés à l'étape 0.3 restent en place. Aucun processus de validation
ne reste actif. Le rapport machine contient les commandes, sorties complètes
de pytest et pip check, résultats et limitations :
[phase_0_validation.json](../reports/phase_0_validation.json).
Le guide [quickstart.md](quickstart.md) décrit une préparation avec des chemins
relatifs et le Python propre à chaque ordinateur.

La phase 1 n'a pas commencé ; dataset, modèle, notebook académique et application
métier restent absents. Les sections suivantes conservent l'historique.


## État actuel après l'étape 0.3-B — 15 décembre 2026

**PASS : l'étape 0.3 est finalisée.** MiKTeX 25.12, latex (MiKTeX-pdfTeX 4.23) et
dvisvgm 3.4.3 sont fonctionnels. La chaîne indépendante LaTeX → DVI → SVG et les
trois MP4 Manim ont été exécutés et inspectés. Les 25 tests existants passent
sans modification ; `pip check` ne signale aucun conflit.

Les 12 dépendances directes, les 146 versions applicatives verrouillées et
pip 26.2.1 sont inchangés. MiKTeX a été installé manuellement par l'utilisateur ;
le paquet externe `preview` 14.0.6 a été ajouté après son autorisation explicite.
Les autres paquets nécessaires étaient présents. Aucun outil LaTeX n'a été ajouté
à requirements.txt et aucune commande pip d'installation n'a été exécutée.

Le dossier `%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64`
figure déjà dans le PATH utilisateur persistant mais manquait dans la session
héritée de l'agent. Il a été ajouté uniquement au PATH des processus de validation.
Les environnements Conda/micromamba et les PATH persistants n'ont pas été modifiés.

Le détail actuel, les versions natives, les commandes et l'historique du blocage
initial figurent dans [manim_setup.md](manim_setup.md). Le verrouillage requiert
`--only-binary=:all: --no-binary=srt` : seule cette dépendance Python pure doit être
construite depuis sa source officielle, sans compilateur natif, pour reproduire
l'environnement Python sur une autre machine.

Les sections suivantes conservent le **compte rendu historique de l'étape 0.2**,
dont les versions et commandes de cette étape, antérieures à Manim. Pour reproduire
l'état actuel, suivre `manim_setup.md` et les fichiers requirements actuels.

## Compte rendu de l'étape 0.2

Validation réalisée le **6 décembre 2026**. Ce document concerne uniquement
l'installation et la validation technique ; toutes les valeurs utilisées dans
les tests sont fictives. Aucun dataset, modèle, notebook académique ou écran de
l'application n'a été créé.

## Caractéristiques confirmées

| Élément | Valeur observée |
| --- | --- |
| Plateforme | Windows x64 |
| Python | 3.13.15, distribution Anaconda, 64 bits |
| pip | 26.2.1, conservé sans mise à jour |
| Projet | `.` |
| `sys.executable` | `.\.venv\Scripts\python.exe` |
| `sys.prefix` | `.\.venv` |
| `sys.base_prefix` | `<PYTHON_SOURCE_ENV>` |
| Paquets du projet | `.venv/Lib/site-packages` exclusivement |
| Isolation | `include-system-site-packages = false` |
| Activation préalable | Aucune ; variables Conda, micromamba et VIRTUAL_ENV absentes à l'inspection |

L'environnement existant a été conservé. Les onze imports directs et les
emplacements de toutes les distributions ont été vérifiés. Un nouveau processus
Python avec `-I`, sans variables d'activation Conda/micromamba, a exécuté NumPy,
Pandas et un rendu Matplotlib Agg sans erreur de DLL ni de compatibilité NumPy.

## Versions directes installées

Versions obtenues avec `importlib.metadata.version`, après installation :

| Paquet | Version | Rôle | Import |
| --- | --- | --- | --- |
| numpy | 2.5.5 | Calcul numérique | PASS |
| pandas | 3.1.2 | Manipulation des données | PASS |
| matplotlib | 3.11.2 | Graphiques | PASS |
| seaborn | 0.13.2 | Graphiques statistiques | PASS |
| scikit-learn | 1.9.1 | Prétraitement, métriques et comparaison ultérieure | PASS (`sklearn`) |
| jupyterlab | 4.6.7 | Environnement notebook | PASS |
| ipykernel | 7.4.0 | Kernel Python | PASS |
| nbconvert | 7.17.2 | Exécution et conversion de notebooks | PASS |
| streamlit | 1.68.0 | Interface interactive ultérieure | PASS |
| plotly | 7.2.0 | Graphiques interactifs | PASS |
| pytest | 9.2.0 | Tests | PASS |

Les 122 paquets ajoutés correspondent aux onze dépendances directes et à leurs
111 dépendances transitives. pip était déjà présent. Aucun paquet interdit, dont
Manim, TensorFlow, PyTorch, Keras, XGBoost, OpenCV, FastAPI, Django ou Flask,
n'a été ajouté.

## Installation effectuée

Une simulation a précédé l'installation :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-cache-dir --index-url https://pypi.org/simple --report .venv/.step02-validation/resolution.json numpy pandas matplotlib seaborn scikit-learn jupyterlab ipykernel nbconvert streamlit plotly pytest
```

Le rapport de résolution a été contrôlé : versions stables, absence de versions
préliminaires, contraintes Python satisfaites par 3.13.15, distributions wheels
sélectionnées pour l'environnement et téléchargements HTTPS sur PyPI ou son
hébergeur `files.pythonhosted.org`. Aucune compilation n'a été nécessaire.

Les versions résolues ont servi de contraintes temporaires pour une transaction
d'installation unique :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-cache-dir --index-url https://pypi.org/simple --constraint .venv/.step02-validation/resolved.txt --report .venv/.step02-validation/installation.json numpy pandas matplotlib seaborn scikit-learn jupyterlab ipykernel nbconvert streamlit plotly pytest
```

Les fichiers `.venv/.step02-validation/*` étaient temporaires et ont été supprimés
après validation. Aucune configuration pip globale, vérification SSL, installation
Python source ou configuration Windows n'a été modifiée.

## Fichiers de dépendances

- `requirements.txt` : les onze dépendances directes, organisées par catégories,
  avec les versions exactes réellement installées.
- `requirements-lock.txt` : sortie contrôlée de
  `.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check freeze`,
  complétée uniquement par deux commentaires d'identification de l'environnement.
  Les 122 entrées sont des contraintes `nom==version`, sans chemin absolu,
  référence locale, URL ou paquet externe. pip lui-même n'y figure pas.

Chaque version directe a été comparée au verrouillage. Le verrouillage complet
correspond à la résolution initiale ; une seconde simulation avec ce fichier
n'a demandé aucune installation supplémentaire. Cet instantané est destiné à
Windows x64 / Python 3.13 ; il ne garantit pas une installation identique sur un
autre système et ne contient pas de hachages d'archives.

## JupyterLab et kernel

Commande exécutée :

```powershell
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name bikeshare-demand --display-name "Python 3.13 - BikeShare Demand"
.\.venv\Scripts\python.exe -m jupyterlab --version
```

- JupyterLab : **4.6.7**.
- Identifiant : **bikeshare-demand**.
- Nom affiché : **Python 3.13 - BikeShare Demand**.
- Configuration : `.venv/share/jupyter/kernels/bikeshare-demand/kernel.json`.
- Premier argument `argv` : l'interpréteur absolu `.venv/Scripts/python.exe` du
  projet ; arguments suivants : `-Xfrozen_modules=off`, `-m`,
  `ipykernel_launcher`, `-f`, `{connection_file}`.

La disponibilité a été vérifiée avec `KernelSpecManager.find_kernel_specs()` et
le contenu de `kernel.json` a été lu. Aucun kernel n'a été installé dans le profil
utilisateur. Le kernel devra être réenregistré si le projet est déplacé.

Un notebook temporaire a vérifié son interpréteur, importé NumPy et Pandas,
contrôlé des opérations fictives et affiché `NOTEBOOK_VALIDATION_PASS` :

```powershell
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute .venv/.step02-validation/validation.ipynb --output executed.ipynb --output-dir .venv/.step02-validation --ExecutePreprocessor.kernel_name=bikeshare-demand --ExecutePreprocessor.timeout=60
```

Résultat : exécution réussie, cellule exécutée une fois, aucune sortie d'erreur et
marqueur attendu présent. Les notebooks temporaires ont été supprimés. Aucun
serveur JupyterLab n'a été lancé et aucun kernel du test ne reste actif.

Pour lancer ultérieurement JupyterLab localement :

```powershell
.\.venv\Scripts\python.exe -m jupyterlab --ip=127.0.0.1 --no-browser
```

Sélectionner le kernel du projet. Arrêter le serveur avec `Ctrl+C` et confirmer
si demandé. Cette commande de lancement est une procédure d'utilisation ; elle
n'a pas été exécutée comme serveur pendant cette étape.

## Smoke tests exécutés

Le programme temporaire a été lancé avec :

```powershell
.\.venv\Scripts\python.exe .venv/.step02-validation/validate_environment.py
```

Il a utilisé des répertoires de configuration et de cache temporaires pour
Matplotlib, IPython et Jupyter, sans configuration globale.

| Vérification | Résultat réellement observé | Statut |
| --- | --- | --- |
| Imports et origines | Onze imports dans `.venv/Lib/site-packages` ; toutes les distributions locales | PASS |
| NumPy | Addition `[[6,8],[10,12]]`, produit `[[19,22],[43,50]]`, résultats finis | PASS |
| Pandas | Dimensions `(3,2)`, moyenne 4, écriture/lecture CSV identique | PASS |
| Matplotlib | Backend Agg, PNG valide de 24 229 octets | PASS |
| Seaborn | Histogramme enregistré en PNG de 12 344 octets | PASS |
| StandardScaler | Valeurs attendues, moyenne 0, écart-type 1 | PASS |
| MAE | Valeur 1 sur données fictives connues ; aucune régression entraînée | PASS |
| Plotly | JSON contrôlé, HTML autonome de 4 823 756 octets, JavaScript intégré | PASS |
| pytest temporaire | Une assertion exécutée, `1 passed in 0.06s` | PASS |
| Jupyter | Kernel local correct et notebook exécuté avec NumPy/Pandas | PASS |
| Streamlit AppTest | Aucun élément exception ; titre, confirmation et métrique 42 présents | PASS |
| Streamlit HTTP | Serveur headless sur `127.0.0.1:64418`, HTTP 200 à `/` | PASS |
| Santé Streamlit | HTTP 200 à `/_stcore/health`, corps `ok` | PASS |
| Arrêt Streamlit | SIGINT demandé au lanceur, sortie 0, port fermé, processus terminé | PASS |
| Nouveau processus isolé | NumPy, Pandas et Matplotlib fonctionnent avec `-I`, sans activation | PASS |

Le script Streamlit temporaire contenait uniquement un titre de validation,
`st.success` et `st.metric`. `streamlit.testing.v1.AppTest.from_file(...).run()`+a contrôlé les éléments. Le serveur a utilisé un port libre et les options
`--server.address=127.0.0.1`, `--server.headless=true`,
`--server.fileWatcherType=none` et `--browser.gatherUsageStats=false`.
Un lanceur temporaire a transmis une demande SIGINT à Streamlit pour obtenir
un arrêt gracieux ; aucun arrêt forcé de repli n'a été nécessaire.

La vérification des processus après les tests n'a trouvé aucun kernel ou serveur
créé par la validation encore actif. Les processus Python préexistants n'ont pas
été arrêtés.

## Vérifications permanentes

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_environment.py -v
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit --version
```

Le fichier de test permanent contient onze cas d'import et quatre cas simples :
NumPy, Pandas, MAE et sérialisation Plotly. Aucun test métier n'est présent.
Les sorties complètes de pytest et pip check sont conservées plus bas.

## Difficultés et avertissements observés

- Le premier contrôle HTML temporaire supposait à tort que le document débutait
  par `<html>` ; Plotly écrit un `DOCTYPE` valide avant cette balise. Ce contrôle
  a été remplacé par une lecture avec `HTMLParser`, avec vérification des balises
  et de l'absence de scripts externes. La validation complète a ensuite réussi.
- PowerShell a présenté une sortie stderr native comme `NativeCommandError`
  pendant la capture du diagnostic. Le mode de capture a été corrigé pour lire
  le code de sortie réel et l'ensemble du diagnostic ; aucune dépendance n'a été
  changée pour ce problème.
- Un contrôle de synthèse comptait à tort 15 groupes de smoke tests, en confondant
  ce nombre avec les 15 tests pytest. Il a été corrigé pour vérifier explicitement
  les 14 groupes enregistrés, tous réussis, puis réexécuté avec succès.
- Un premier contrôle final des processus a détecté son propre lanceur PowerShell,
  dont la ligne de commande contenait les mots recherchés. Le filtre a été limité
  aux exécutables Python/Jupyter/Streamlit avant de refaire le contrôle.
- nbconvert/ZeroMQ a averti que la boucle Windows Proactor ne fournit pas
  `add_reader` ; un thread sélecteur de repli a été créé automatiquement par
  Tornado. Le notebook a réussi. Aucune politique asyncio globale n'a été modifiée.
- Le kernel a signalé une communication TCP non chiffrée pour ce lancement local.
  Aucun accès distant n'a été configuré et le kernel du test a été arrêté.
- AppTest a émis un avertissement `missing ScriptRunContext` sur le thread principal
  en mode de test. Aucun élément exception n'a été produit et tous les éléments
  attendus ont été vérifiés.

Aucune erreur de DLL ou de compatibilité NumPy, aucun conflit pip et aucune
limitation bloquante n'ont été observés après les corrections du contrôle.

## Précautions liées à la source micromamba

Le venv repose sur l'installation indiquée par `sys.base_prefix`. Ne pas déplacer,
supprimer ou remplacer cet environnement source pendant son utilisation. Le
processus Windows peut apparaître avec le chemin de l'exécutable source derrière
le lanceur du venv ; `sys.executable`, `sys.prefix` et l'origine des paquets sont
les contrôles utilisés pour confirmer l'environnement effectif.

Les installations ont toutes utilisé l'interpréteur du projet et n'ont pas
nécessité `conda activate` ou `micromamba activate`. Les 180 fichiers de
métadonnées des distributions de l'environnement source ont été comparés par
SHA-256 avant et après installation : aucun changement. Aucun paquet n'a été
ajouté dans le répertoire utilisateur Python 3.13 contrôlé. Les autres
environnements Conda/micromamba n'ont fait l'objet d'aucune commande d'installation.

## Reproduire sur un autre ordinateur

1. Prévoir Windows x64 et une installation Python 3.13 compatible, idéalement
   3.13.15 pour reproduire la version validée. Ne pas copier `.venv`.
2. Copier les sources du projet et les deux fichiers requirements.
3. Créer un nouvel environnement uniquement sur la machine de destination, avec
   un chemin Python explicite adapté à cette machine :

```powershell
& 'C:\chemin\vers\python.exe' -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name bikeshare-demand --display-name "Python 3.13 - BikeShare Demand"
.\.venv\Scripts\python.exe -m pytest tests/test_environment.py -v
.\.venv\Scripts\python.exe -m pip check
```

L'installation depuis `requirements.txt` conserve les versions directes mais
peut résoudre différemment les dépendances transitives ; privilégier le fichier
lock pour reproduire cet instantané. En cas d'échec de la simulation, examiner
la version Python, l'architecture et les wheels disponibles avant toute
modification. Ne pas installer de compilateur ou changer Python automatiquement.

## Contrôle du périmètre et état final

Les fichiers temporaires de validation ont été supprimés après vérification de
leurs chemins. `.venv` et les caches Python/pytest restent ignorés par Git.
Les nouveaux fichiers requirements-lock, documentation et tests sont suivables.
Les `.gitkeep` préexistants sont conservés. Aucun commit ni dépôt distant n'a été
créé. À la fin de cette étape 0.2, Manim n'était pas installé et aucune phase
métier ni étape 0.3 n'avait été commencée.

**Étape 0.2 terminée : environnement installé et validations réussies.**

## Sorties complètes

### pytest permanent

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 15 items

tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [  6%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 13%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 20%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 26%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 33%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 40%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 46%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 53%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 60%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 66%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 73%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 80%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 86%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 93%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [100%]

============================= 15 passed in 5.84s ==============================
```

### pip check

```text
No broken requirements found.
```


> Publication GitHub : chemins personnels remplacés par des chemins relatifs, `%LOCALAPPDATA%` ou `<PYTHON_SOURCE_ENV>`. Les sorties historiques conservent leurs résultats ; ces marqueurs ne sont pas des commandes à exécuter.
