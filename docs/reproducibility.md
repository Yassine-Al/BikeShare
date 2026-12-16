# Reproductibilité et commandes

Exécuter depuis la racine de sa propre copie. L'audit technique final utilise
les artefacts existants ; il n'entraîne pas BikeShare, ne sélectionne aucun
nouveau modèle et n'ouvre aucune nouvelle campagne test.

## Environnement

Windows x64 et Python **3.13.15** constituent la plateforme validée. Un nouvel
ordinateur peut utiliser sa propre installation compatible ; micromamba n'est
pas imposé. Sur ce poste, `.venv` dépend du Python source micromamba : conserver
cette installation tant que le venv l'utilise. Vérifier localement :

```powershell
.\.venv\Scripts\python.exe -c "import sys; print(sys.executable); print(sys.prefix); print(sys.base_prefix)"
```

Sur **une nouvelle copie sans environnement**, créer son venv avec son propre
Python 3.13, par exemple `py -3.13 -m venv .venv` si le lanceur est disponible.
Ne pas copier le venv ni recréer celui de ce poste. Puis :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-binary=srt --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-binary=srt --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name bikeshare-demand --display-name "Python 3.13 - BikeShare Demand"
```

Ces installations ne sont pas exécutées pendant l'audit. `requirements.txt`
énumère les 12 dépendances directes ; `requirements-lock.txt` fixe 146 paquets
applicatifs, sans pip ni hachages. Le lock Windows/Python 3.13 n'est pas universel.
Une simulation réussie n'est pas une reproduction sur un nouvel ordinateur :
**aucune installation sur un autre poste n'est déclarée vérifiée**.
L'exception srt concerne une source Python pure nécessaire à Manim, sans compilateur natif.

MiKTeX est externe à pip. Installer/configurer manuellement si nécessaire ; voir
[les instructions existantes](quickstart.md) et [l'historique Manim](manim_setup.md).
Les paquets nécessaires sont standalone, preview, babel, babel-english, amsmath
et amsfonts (qui fournit amssymb). Un ancien terminal peut utiliser ce PATH temporaire :

```powershell
$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
if (-not (Test-Path (Join-Path $texBin 'latex.exe'))) { throw 'latex absent' }
if (-not (Test-Path (Join-Path $texBin 'dvisvgm.exe'))) { throw 'dvisvgm absent' }
$env:PATH = $texBin + ';' + $env:PATH
```

Adapter ce dossier à l'installation locale. Aucun PATH persistant, profil,
politique d'exécution ou environnement Conda/micromamba n'est à modifier.

## Consulter et exécuter le support académique

```powershell
.\.venv\Scripts\python.exe -m jupyterlab --ip=127.0.0.1 --no-browser
.\.venv\Scripts\python.exe -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.kernel_name=bikeshare-demand --KernelManager.ip=127.0.0.1 --ExecutePreprocessor.timeout=180 notebooks/BikeShare_Demand_AI.ipynb
```

Le notebook principal recharge les rapports, figures et états ; seul son exemple
synthétique de 21 points est entraîné. Les cinq notebooks intermédiaires restent
des archives exécutées. Ne pas lancer en bloc tous les notebooks historiques :
certains scripts intermédiaires régénèrent des figures ou rapports de leur phase.
Sur Windows, Jupyter peut signaler un avertissement Proactor/ZMQ ; le kernel
reste limité à localhost. Aucun serveur Jupyter n'a besoin de rester actif après nbconvert.

## Audit en lecture seule

```powershell
.\.venv\Scripts\python.exe scripts/validate_dataset_phase.py
.\.venv\Scripts\python.exe scripts/audit_scientific_consistency.py
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

Le premier réutilise les validateurs de données et leurs avertissements documentés.
Le second vérifie sources, manifeste, fit train, sélection et concordance des
métriques des prédictions déjà archivées. Il n'appelle ni run_training ni run_evaluation.
Les tests de livraison requièrent le notebook exécuté et les quatre MP4 locaux.
Les vidéos ne sont pas versionnées : les inclure à la livraison ou les rendre
depuis les sources. Pour une cache Matplotlib non accessible, définir temporairement
MPLCONFIGDIR vers un dossier local de travail, sans changer Windows.

## Reproduire volontairement l'entraînement — distinct de l'audit

Ces commandes **ne sont pas exécutées ici**. Dans une copie complète déjà verrouillée,
train_models.py relit la sélection existante sans refit. evaluate_models.py réutilise
la campagne et peut régénérer ses figures ; il ne faut pas le confondre avec l'audit.

Pour une véritable nouvelle reproduction, préparer **un répertoire expérimental neuf**
avec les mêmes sources, dépendances, données brutes, docs et config. Les sorties
data/processed, models/preprocessors, models/trained et rapports générés doivent
y être initialement absents. Ne retirer aucun artefact de la copie de référence.
Puis, volontairement dans cette copie expérimentale seulement :

```powershell
.\.venv\Scripts\python.exe scripts/run_preprocessing.py
.\.venv\Scripts\python.exe scripts/train_models.py
.\.venv\Scripts\python.exe scripts/evaluate_models.py
```

Conserver les frontières et versions, les seeds des exemples, l'initialisation zéro,
les hyperparamètres et le contrôle du nombre de threads BLAS du script. Comparer
les sorties numériques avec tolérance flottante ; durées, dates et empreintes de
rapports contenant des timestamps ne seront pas nécessairement identiques.
Une nouvelle campagne appartient à cette expérience séparée, pas à l'audit actuel.

## Reproduire les quatre animations

Depuis la racine avec MiKTeX accessible. La relance remplace le clip homonyme :
préserver toute version personnelle avant de lancer. Les médias intermédiaires
utilisent un dossier distinct des anciens smoke tests.

```powershell
New-Item -ItemType Directory -Force video/animations | Out-Null
$animationDir = (Resolve-Path video/animations).Path
$options = @('--config_file','manim.cfg','--renderer=cairo','--format=mp4','--disable_caching','--media_dir','manim/media/phase10','-r','1920,1080','--fps','30')
.\.venv\Scripts\python.exe -m manim @options --output_file (Join-Path $animationDir '01_linear_regression.mp4') manim/scenes/linear_regression.py LinearRegressionScene
.\.venv\Scripts\python.exe -m manim @options --output_file (Join-Path $animationDir '02_mean_squared_error.mp4') manim/scenes/mean_squared_error.py MeanSquaredErrorScene
.\.venv\Scripts\python.exe -m manim @options --output_file (Join-Path $animationDir '03_gradient_descent.mp4') manim/scenes/gradient_descent.py GradientDescentScene
.\.venv\Scripts\python.exe -m manim @options --output_file (Join-Path $animationDir '04_model_convergence.mp4') manim/scenes/model_convergence.py ModelConvergenceScene
.\.venv\Scripts\python.exe scripts/assemble_manim_clips.py
```

L'assemblage facultatif refuse d'écraser une compilation existante. Pour prévisualiser,
choisir 854×480 à 15 FPS et un autre dossier de sortie. Les quatre vidéos et la
compilation validées sont conservées ; aucun rendu Full HD n'est relancé par cet audit.

## Reproduire les vérifications UI sans rejouer toute la revue manuelle

La suite tests/test_ui_redesign.py complète les tests d’application et des fonctions
avancées : elle vérifie les sections Analytics, le reset Explorer, les presets et
résultats obsolètes, le pipeline et les lecteurs vidéo. La commande globale pytest
les inclut déjà ; inutile de répéter ces trois suites si la suite complète réussit.

Les captures ne sont pas régénérées par les tests : elles proviennent de Chrome
réel et sont indexées dans presentation/assets_index.md. Les mêmes conditions
doivent conserver exactement les mêmes sorties sauvegardées. Ne pas mélanger la
journée par défaut season=1 (total ≈4145,06) et le preset Morning rush hour season=2
(≈4889,12) : ces hypothèses différentes expliquent les totaux différents.

Le fichier reports/final_technical_audit.json enregistre les commandes et résultats
réellement observés. Une inspection sur le poste actuel et une simulation de lock
ne démontrent pas une installation complète sur un autre ordinateur.
