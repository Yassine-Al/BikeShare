# Démarrage de BikeShare Demand AI

L'environnement, les données, le modèle NumPy V2, l'application à huit pages et
les quatre animations sont disponibles. Le [notebook principal exécuté](../notebooks/BikeShare_Demand_AI.ipynb)
constitue le support académique. Cette page conserve les instructions de préparation
du poste ; les commandes courantes sont dans [reproducibility.md](reproducibility.md).
Les rapports anciens décrivent leur phase, sans remplacer l'état courant du README
et de l'audit final. La revue visuelle Streamlit desktop/mobile reste à effectuer.

## Prérequis

- Windows x64 et Git. La plateforme auditée est Windows build 26300.
- Python **3.13.15, 64 bits**, recommandé pour reproduire les versions validées.
  Choisir une installation locale disponible ; micromamba n'est pas obligatoire.
- Une installation personnelle de MiKTeX avec `latex` et `dvisvgm`.
  Les versions auditées sont MiKTeX 25.12 et dvisvgm 3.4.3.
- Accès HTTPS à PyPI pour les paquets Python, et aux dépôts officiels MiKTeX
  pour une installation manuelle initiale.

Exécuter les commandes depuis la racine de sa propre copie du projet. Ne pas
copier `.venv` depuis un autre ordinateur : il contient des chemins locaux et
dépend de l'installation Python qui l'a créé.

## Créer son environnement et installer le verrou

Sur un **nouvel ordinateur uniquement**, choisir son interpréteur Python puis :

```powershell
# Si le lanceur Python Windows est disponible :
py -3.13 -m venv .venv
# Sinon, utiliser le chemin de son propre python.exe avec -m venv .venv.
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
```

Vérifier la version et l'architecture avant l'installation. Ne pas recréer un
environnement existant sans analyser son état. L'activation n'est pas nécessaire.
Le pip observé lors de la validation est 26.2.1 ; il est un outil de l'environnement
et n'est pas inclus dans le verrou des 146 paquets applicatifs.

```powershell
# Simulation d'une installation propre : aucune installation dans .venv.
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --ignore-installed --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
# Installation a effectuer par le membre qui prepare son nouvel environnement.
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip check
```

`requirements.txt` décrit les **12 dépendances directes** avec leurs versions.
`requirements-lock.txt` fixe les **146 dépendances directes et transitives**.
L'exception `--no-binary=srt` concerne uniquement une dépendance Python pure de
Manim distribuée en source ; aucun compilateur natif n'a été requis sur la
plateforme auditée. Ne pas relâcher arbitrairement les autres contraintes.

Le verrou est un instantané `pip freeze`, sans hachages et sans contraintes de
plateforme explicites. Il vise Windows x64 / Python 3.13 ; sa résolution réussie
sur la machine auditée ne démontre pas une installation complète sur une autre
machine, un autre système ou une autre version de Python. Refaire les contrôles
sur chaque ordinateur. Ne pas modifier les versions pour contourner un échec
sans identifier la cause.

## Préparer MiKTeX manuellement

Installer MiKTeX depuis son [site officiel](https://miktex.org/download), de
préférence pour l'utilisateur courant. Lire et accepter soi-même les conditions
éventuelles. Dans MiKTeX Console, vérifier uniquement les paquets nécessaires :
`standalone`, `preview`, `babel`, `babel-english`, `amsmath` et `amsfonts`.
Ce dernier fournit aussi `amssymb.sty`. Autoriser explicitement les installations
nécessaires selon les règles du projet ; aucun script du dépôt ne les réalise.

```powershell
Get-Command latex,dvisvgm
latex --version
dvisvgm --version
kpsewhich standalone.cls
kpsewhich preview.sty
kpsewhich babel.sty
kpsewhich english.ldf
kpsewhich amsmath.sty
kpsewhich amsfonts.sty
kpsewhich amssymb.sty
```

Pour une installation privée standard, si un ancien terminal ne trouve pas les
outils, vérifier leur existence puis ajouter leur dossier au **processus actuel** :

```powershell
$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
if (-not (Test-Path -LiteralPath (Join-Path $texBin 'latex.exe'))) { throw 'latex.exe absent' }
if (-not (Test-Path -LiteralPath (Join-Path $texBin 'dvisvgm.exe'))) { throw 'dvisvgm.exe absent' }
$env:PATH = $texBin + ';' + $env:PATH
latex --version
dvisvgm --version
```

Adapter le dossier si MiKTeX a été installé ailleurs. Une nouvelle fenêtre
PowerShell hérite du processus qui l'ouvre : `-NoProfile` ne recharge pas le PATH
de la session utilisateur Windows. Après une installation manuelle ayant déjà
ajouté MiKTeX au PATH utilisateur, relancer le terminal depuis une session à jour
ou utiliser l'ajout temporaire ci-dessus. Ne pas modifier le PATH persistant ni
la stratégie d'exécution globale pour ces vérifications.

MiKTeX n'est pas un paquet pip. Aucun FFmpeg externe ou Ghostscript n'a été
nécessaire aux smoke tests validés avec PyAV, Cairo et Pango.

## Enregistrer le kernel et lancer JupyterLab

Sur sa propre machine, enregistrer le kernel avec **son propre** `.venv` :

```powershell
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name bikeshare-demand --display-name "Python 3.13 - BikeShare Demand"
.\.venv\Scripts\python.exe -m jupyterlab --version
Get-Content .venv/share/jupyter/kernels/bikeshare-demand/kernel.json
.\.venv\Scripts\python.exe -m jupyterlab --ip=127.0.0.1 --no-browser
```

Choisir **Python 3.13 - BikeShare Demand**. Le `argv[0]` du kernel doit pointer
vers le Python du `.venv` local. Arrêter le serveur avec `Ctrl+C`, puis confirmer
si demandé. Ouvrir notebooks/BikeShare_Demand_AI.ipynb ; son exécution ne réentraîne
pas BikeShare, uniquement un petit exemple synthétique identifié.

## Vérifier l'environnement

```powershell
powershell.exe -NoProfile -File scripts/check_environment.ps1
# Commandes equivalentes pour les principaux controles :
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m streamlit --version
.\.venv\Scripts\python.exe -m manim --version
```

Le script identifie la racine depuis son emplacement et utilise le Python du
projet. Il vérifie les deux outils LaTeX, ajoute leur chemin temporairement si
nécessaire, lance pip check et pytest, restaure le PATH initial et retourne un
code non nul en cas d'échec. Il n'installe rien et ne change aucune politique.
Les 25 tests initiaux restent inclus dans la suite complète actuelle. Le nombre
réellement exécuté et les résultats sont dans [l'audit final](../reports/final_technical_audit.md).
Les tests vidéo exigent les quatre MP4 locaux et le test académique exige le
notebook principal exécuté. Le compte de 162 tests appartient à l'historique de phase 1.
Si une politique locale interdit les scripts, exécuter les commandes explicites
ci-dessus et traiter la politique avec le responsable du poste, sans la modifier
globalement pour ce projet.

## Rendre les scènes techniques Manim

```powershell
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/geometry_test.py GeometryTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/math_test.py MathFormulaTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/plot_test.py RegressionPlotTest
# Verification fraiche, avec un dossier de medias qui ne doit pas deja exister :
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg --media_dir manim/media/fresh-check --disable_caching --no_latex_cleanup manim/smoke_tests/math_test.py MathFormulaTest
```

Renommer le dossier isolé à chaque nouveau contrôle pour éviter la réutilisation
de SVG LaTeX existants. Cairo et 854 × 480 à 30 FPS sont configurés dans
`manim.cfg`. Ne pas ajouter `-ql`, qui impose 15 FPS. Les médias sont ignorés par
Git. Les sources restent suivables. Voir [manim_setup.md](manim_setup.md) pour
l'historique et [environment.md](environment.md) pour les résultats observés.

## Précautions liées au Python source

Le `.venv` de la machine auditée provient d'une installation Python gérée par
micromamba. Il fonctionne sans activer cet environnement source, qui doit toutefois
rester disponible tant que ce `.venv` en dépend. Ne pas déplacer ou modifier cette
installation. Sur une autre machine, utiliser son propre Python compatible et
refaire les tests. Le rapport [phase_0_validation.json](../reports/phase_0_validation.json)
consigne une validation locale, pas une garantie universelle de portabilité.

## Vérifier les livrables de la phase 1

Les données officielles et leurs métadonnées doivent déjà se trouver dans
`data/raw` pour cet audit hors ligne. Sur une nouvelle copie qui ne les contient
pas, consulter [dataset.md](dataset.md) pour la procédure distincte d'acquisition
officielle ; le validateur global ne télécharge rien.

```powershell
.\.venv\Scripts\python.exe scripts/validate_data_dictionary.py
.\.venv\Scripts\python.exe scripts/validate_feature_spec.py
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

Si latex/dvisvgm sont absents du PATH d'un ancien terminal, appliquer la procédure
temporaire MiKTeX décrite plus haut avant pytest. Le script global trouve sa
racine depuis son fichier, fonctionne depuis un autre répertoire et n'écrit rien
par défaut. `--report chemin/nouveau-rapport.json` génère un JSON strict, en
refusant tout écrasement. Il ne lance pas pytest, pip check ou Git implicitement.

Résultats de référence : [synthèse de phase 1](../reports/phase_1_validation.md)
et [rapport structuré](../reports/phase_1_validation.json). Les anciens rapports
sont conservés : 1.1 acquisition, 1.2 qualité, 1.3 dictionnaire/conventions,
1.4 conception des variables et contrats. La qualité reste utilisable avec réserves :
165 heures absentes ne valent pas zéro ; saisons et températures présentent des
contradictions documentaires ; unité physique du vent et fuseau sont inconnus.
Les anciennes formulations futures décrivent la clôture de la phase 1. Dans
l'état courant, les frontières sont fixées dans config/split_spec.json ; le
preprocessing est sauvegardé, V2 est sélectionné sur validation avant le test et
l'application recharge ces artefacts. L'EDA reste limitée à train. Consulter
le README et l'audit final pour les résultats actuels ; ne pas relancer les
phases historiques pour réaliser un simple audit de la copie verrouillée.
