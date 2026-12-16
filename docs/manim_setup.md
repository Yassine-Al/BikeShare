# Manim Community — installation et validation de l'étape 0.3

## Finalisation 0.3-B — 15 décembre 2026

**Statut final : PASS.** Les trois scènes vidéo, la chaîne LaTeX → DVI → SVG,
les inspections visuelles, les 25 tests et pip check ont effectivement réussi.
Les formules, les scripts de scènes, les tests et manim.cfg sont inchangés.
Aucune animation académique définitive n'a été développée et aucune étape suivante
n'a été commencée. Le compte rendu initial PARTIAL est conservé plus bas.

### Installation MiKTeX et outils

MiKTeX **25.12** a été installé manuellement par l'utilisateur dans
`%LOCALAPPDATA%\Programs\MiKTeX`. Le rapport `initexmf --report`
confirme `SharedSetup: no`, `AdminMode: no` et `RootPrivileges: no`.

Les exécutables suivants sont dans `miktex/bin/x64/` sous cette installation :

| Exécutable | Version réellement observée | État |
| --- | --- | --- |
| latex.exe | MiKTeX-pdfTeX 4.23 (MiKTeX 25.12), moteur pdfTeX 1.40.28 | PASS |
| dvisvgm.exe | 3.4.3 | PASS |
| kpsewhich.exe | MiKTeX 25.12 | PASS |
| miktex.exe | One MiKTeX Utility 1.11 (MiKTeX 25.12) | PASS |

L'installation était absente du PATH hérité par la session de l'agent mais était
**déjà inscrite dans le PATH utilisateur persistant**. Le PATH système ne la
contenait pas. Il s'agissait donc d'un environnement de terminal ancien, sans
nécessité de changement persistant par l'agent. Les contrôles et sous-processus
ont utilisé uniquement un ajout de PATH local au processus :

```powershell
$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
$env:PATH = $texBin + ';' + $env:PATH
Get-Command latex,dvisvgm
where.exe latex
where.exe dvisvgm
latex --version
dvisvgm --version
```

Un nouveau terminal utilisateur peut aussi reprendre le PATH existant. Aucun
PATH utilisateur/système, profil PowerShell ou paramètre Windows n'a été modifié.
Le bac à sable de l'agent refusait initialement l'accès au dossier MiKTeX ; les
contrôles ont utilisé l'accès autorisé hors bac à sable, sans élévation
administrateur de MiKTeX. Ce refus ne signalait pas une installation défectueuse.

### Paquets du template réellement utilisé

Le template de Manim 0.22.1 reste `standalone[preview]`, `babel[english]`,
`amsmath` et `amssymb`, avec l'environnement mathématique `align*` de MathTex.
La liste officielle `miktex packages list --template ...`, `findtexmf` et
`kpsewhich` ont été utilisés. État final :

| Paquet MiKTeX | Version | Action | Statut |
| --- | --- | --- | --- |
| amsfonts | 3.04 | Déjà présent | PASS |
| amsmath | 2.17z | Déjà présent | PASS |
| babel | 25.17 | Déjà présent | PASS |
| babel-english | 3.3r | Déjà présent | PASS |
| preview | 14.0.6 | Installé avec autorisation utilisateur | PASS |
| standalone | 1.5a | Déjà présent | PASS |

`amssymb.sty` est fourni par `amsfonts` ; il n'a pas été installé comme un paquet
pip ou un paquet MiKTeX distinct. Les fichiers suivants ont tous été localisés
avec `kpsewhich`, puis leur existence réelle a été vérifiée. Les chemins sont
relatifs à la racine MiKTeX privée :

| Fichier | Chemin | Statut |
| --- | --- | --- |
| `standalone.cls` | `tex/latex/standalone/standalone.cls` | PASS |
| `preview.sty` | `tex/latex/preview/preview.sty` | PASS |
| `babel.sty` | `tex/generic/babel/babel.sty` | PASS |
| `english.ldf` | `tex/latex/babel-english/english.ldf` | PASS |
| `amsmath.sty` | `tex/latex/amsmath/amsmath.sty` | PASS |
| `amsfonts.sty` | `tex/latex/amsfonts/amsfonts.sty` | PASS |
| `amssymb.sty` | `tex/latex/amsfonts/amssymb.sty` | PASS |

Le seul paquet requis manquant au départ était **preview 14.0.6**. La compilation
avec l'installateur automatique désactivé confirmait `preview.sty not found`.
Après **autorisation explicite de l'utilisateur dans cette conversation**, la
commande officielle suivante a été exécutée :

```powershell
& (Join-Path $texBin 'miktex.exe') packages install preview
```

Code de sortie 0 ; la vérification officielle est passée de
`preview|false|14.0.6` à `preview|true|14.0.6`. Aucun autre paquet supplémentaire
n'était nécessaire. Aucune mise à jour générale de MiKTeX n'a été lancée et aucun
logiciel FFmpeg ou Ghostscript n'a été installé.

### Validation indépendante LaTeX → DVI → SVG

Un document temporaire contenant `\hat{y} = w x + b` a été généré avec le template
installé et l'environnement `align*`. Commandes réellement exécutées avec des
chemins absolus vers les outils détectés ; `PROBE` représente le dossier
`.venv/.step03b-validation/latex-probe` créé pour ce contrôle :

```text
latex.exe --disable-installer --disable-write18 --interaction=nonstopmode --halt-on-error --output-directory=PROBE PROBE/validation.tex
dvisvgm.exe --no-fonts --output=PROBE/validation.svg PROBE/validation.dvi
```

Les commandes shell et l'installation automatique de paquets étaient explicitement
**désactivées**. La compilation a retourné 0 et produit un DVI de **1704 octets**.
La conversion dvisvgm a retourné 0 et produit un SVG de **7575 octets**. Son XML,
sa racine SVG, ses dimensions positives, ses **7 tracés** et ses **7 utilisations
de glyphes** ont été contrôlés. Le SVG a aussi été rasterisé et réellement
inspecté : la formule complète est présente, lisible et correctement cadrée.
Les fichiers `.tex`, `.aux`, `.log`, `.dvi` et `.svg` de ce contrôle temporaire ont
été supprimés après vérification ; les journaux capturés et la prévisualisation
restent dans les médias locaux ignorés.

### Trois rendus relancés et vérifiés

```powershell
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/geometry_test.py GeometryTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/math_test.py MathFormulaTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/plot_test.py RegressionPlotTest
```

| Scène | Code | Rendu mesuré | Taille MP4 (octets) | Résolution | FPS | Durée vidéo | Frames décodées | Segments en cache | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GeometryTest | 0 | 1.783 s | 49986 | 854 × 480 | 30 | 5.0 s | 150 | 5 | PASS |
| MathFormulaTest | 0 | 4.202 s | 93480 | 854 × 480 | 30 | 8.0 s | 240 | 0 | PASS |
| RegressionPlotTest | 0 | 2.064 s | 95699 | 854 × 480 | 30 | 7.0 s | 210 | 6 | PASS |

MP4 conservés :

- `manim/media/videos/geometry_test/480p30/GeometryTest.mp4`.
- `manim/media/videos/math_test/480p30/MathFormulaTest.mp4`.
- `manim/media/videos/plot_test/480p30/RegressionPlotTest.mp4`.

Les trois fichiers ont été entièrement décodés avec PyAV. Les cinq segments de
GeometryTest et les six segments de RegressionPlotTest ont été repris du cache,
puis les MP4 ont été réassemblés et vérifiés. **Les sept segments de MathFormulaTest
ont été calculés sans cache vidéo** ; ses trois formules ont des SVG valides.
La détection du cache tient compte des retours à la ligne de Rich dans les journaux.
Ces durées de rendu ne sont pas un benchmark.

Les images finales inspectées sont conservées sous
`manim/media/validation/step03b/` : géométrie à 3,5 s, graphique à 5 s et chacune
des trois formules à **1,5 s**, **3,5 s**, **6 s**. Régression linéaire, coût MSE et
descente de gradient sont présents, centrés, lisibles et entièrement visibles.
Aucune formule ni aucun test n'a été modifié pour obtenir ce résultat.

`reports/manim_render_validation.json` contient les résultats actuels et un champ
`history` par scène conservant intégralement les anciens résultats initiaux,
notamment le blocage de MathFormulaTest. L'entrée MathFormulaTest conserve aussi
les versions et chemins LaTeX, les paquets et le résultat de la chaîne indépendante.

### Pytest et dépendances

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

**25 passed in 3.53s**, code 0. Les deux tests LaTeX initiaux passent sans
suppression, désactivation ou modification. `pip check` retourne 0 :
`No broken requirements found.`. Les 146 paquets applicatifs ont été comparés au
lock et à l'inventaire précédent : versions identiques, aucun ajout ni retrait.
pip reste à 26.2.1 ; Manim reste à 0.22.1. Les deux fichiers requirements sont
inchangés ; MiKTeX reste un outil externe. Aucun environnement Conda/micromamba
n'a été modifié.

### Difficultés réellement rencontrées et corrigées

- Le PATH de la session était ancien ; seul le PATH des processus de validation
  a été complété, en réutilisant l'installation existante.
- `kpsewhich preview.sty` attendait avec le paquet absent et le mode d'installation
  « demander d'abord ». Seul ce diagnostic a été interrompu ; la console MiKTeX
  préexistante de l'utilisateur n'a pas été arrêtée. `findtexmf` sans
  `--must-exist` et la liste officielle ont permis le diagnostic sans installation
  implicite. Le paquet a ensuite été installé après accord explicite.
- Une première commande PowerShell a été rejetée avant exécution à cause d'une
  apostrophe typographique dans son message d'erreur ; elle a été corrigée.
- Le premier document temporaire insérait la formule hors mode mathématique :
  `\hat allowed only in math mode`. Seul ce document de validation a été corrigé
  pour utiliser `align*`, comme MathTex. Le script des trois formules est inchangé.
- La prévisualisation temporaire du SVG nécessitait une caméra explicite avec
  Manim 0.22.1 ; l'outil de contrôle utilise `Camera()` sans modifier la bibliothèque.
  Son zoom initial trop fort a été remplacé par une largeur adaptée, puis l'image
  complète a été réinspectée. Cela ne concernait pas les vidéos produites.
- Le premier appel de version LaTeX a émis un rappel MiKTeX concernant la
  vérification des mises à jour. Aucune mise à jour générale n'a été lancée par
  l'agent ; les compilations et validations finales ont réussi.

Aucune limitation bloquante ne subsiste pour l'étape 0.3. Les processus de rendu
sont terminés et les fichiers temporaires ont été nettoyés. Aucune étape 0.4,
phase 1, donnée, régression entraînée, application métier ou animation académique
définitive n'a été commencée. Aucun commit ou dépôt distant n'a été créé.

### Sorties complètes de la validation finale

#### pytest

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 25 items

tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [  4%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [  8%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 12%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 16%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 20%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 24%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 28%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 32%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 36%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 40%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 44%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 48%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 52%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 56%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 60%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 64%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 68%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 72%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 76%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 80%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 84%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 88%]
tests/test_manim_environment.py::test_video_components PASSED            [ 92%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 96%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================= 25 passed in 3.53s ==============================
```

#### pip check

```text
No broken requirements found.
```

## Historique initial de l’étape 0.3 — avant MiKTeX

Les sections ci-dessous sont conservées comme historique du premier lancement PARTIAL.
Leurs limitations sont résolues par la validation 0.3-B décrite ci-dessus.

**Statut : PARTIAL.** Manim fonctionne et deux vidéos sont validées. Le rendu
MathTex est **BLOCKED** : aucune distribution LaTeX ni aucun exécutable `latex`
ou `dvisvgm` n'a été détecté. Aucun logiciel système n'a été installé. Les trois
scènes sont des validations techniques, pas les animations définitives.

### Environnement confirmé

- Windows x64 ; Python 3.13.15, 64 bits ; pip 26.2.1 conservé.
- Projet : `.`.
- Interpréteur utilisé pour toutes les opérations Python :
  `.\.venv\Scripts\python.exe`.
- `.venv` conservé, isolé des paquets système ; aucune activation Conda/micromamba.
- Source Python : `<PYTHON_SOURCE_ENV>`.
  Conserver cette installation tant que le venv l'utilise.
- Espace libre initial : 346 353 229 824 octets, soit environ 322,6 Gio.

Avant installation, les 15 tests existants ont réussi en 4,76 s et `pip check`
a répondu `No broken requirements found.`. L'inventaire initial a été enregistré
avant toute installation et est conservé avec l'inventaire final dans
`reports/manim_dependency_inventory.json`.

### Références officielles consultées

- [Installation Manim](https://docs.manim.community/en/stable/installation.html).
- [Ancienne adresse Windows](https://docs.manim.community/en/stable/installation/windows.html),
  consultée mais sans contenu exploitable ; les instructions actuelles sont dans
  [Installing Manim locally](https://docs.manim.community/en/stable/installation/uv.html).
- [FAQ générale](https://docs.manim.community/en/stable/faq/general.html).
- [Manim sur PyPI](https://pypi.org/project/manim/).
- [Configuration Manim](https://docs.manim.community/en/stable/guides/configuration.html).
- [Téléchargement MiKTeX](https://miktex.org/download) et
  [installation Windows](https://miktex.org/howto/install-miktex).
- [Téléchargement FFmpeg](https://ffmpeg.org/download.html).

La version stable disponible retenue est **Manim Community 0.22.1**. Elle déclare
Python >= 3.11 et Python 3.13 parmi les versions prises en charge. ManimGL et
manimlib n'ont pas été installés.

### Installation Python et résolution

Première simulation exécutée, avec le verrouillage existant comme contraintes :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-cache-dir --index-url https://pypi.org/simple -c requirements-lock.txt --report .venv/.step03-validation/resolution.json manim
```

Elle a échoué car `srt>=3.0.0`, requis par Manim, ne dispose pas de wheel publiée.
Ce blocage de format de distribution n'était pas un conflit avec NumPy ou les
122 versions verrouillées. La simulation adaptée a autorisé uniquement cette
dépendance à utiliser son archive source officielle :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -c requirements-lock.txt --report .venv/.step03-validation/resolution-compatible.json manim==0.22.1
```

L'archive `srt` a été vérifiée contre le SHA-256 du rapport PyPI et inspectée :
Python pur, aucune extension C/Cython/native et aucun `ext_modules` dans son
script de construction. Les autres nouveaux paquets ont des wheels compatibles.
Toutes les versions choisies sont stables et leurs contraintes Python acceptent
3.13.15. Le rapport ne proposait aucune modification des paquets existants.

L'installation a utilisé le verrouillage initial et un second fichier temporaire
de contraintes correspondant exactement aux 24 ajouts résolus :

```powershell
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -c requirements-lock.txt -c .venv/.step03-validation/new-constraints.txt --report .venv/.step03-validation/installation.json manim==0.22.1
```

pip a construit `srt-3.5.3-py3-none-any.whl` sans compilation native. Aucun
compilateur système n'a été installé. Les fichiers temporaires de résolution ont
été supprimés après conservation des résultats dans les rapports et ce document.

**Bilan : 24 ajouts, aucune version modifiée, aucune suppression.** Les 122
versions applicatives précédentes et pip sont conservés. Le nouveau verrouillage
contient **146 paquets applicatifs**, sans chemin local ni référence externe.
`requirements.txt` contient désormais 12 dépendances directes, dont
`manim==0.22.1`. Les outils LaTeX ne sont pas des dépendances pip.

Ajouts réellement installés :

```text
audioop-lts==0.2.2
av==19.0.2
cloup==4.0.0
decorator==5.3.2
glcontext==3.2.0
isosurfaces==0.1.2
manim==0.22.1
ManimPango==0.7.1
mapbox_earcut==2.1.0
markdown-it-py==4.3.0
mdurl==0.1.2
moderngl==5.13.0
moderngl-window==3.1.1
networkx==3.7
pycairo==1.29.2
pydub==0.25.1
pyglet==2.1.19
pyglm==2.8.4
rich==15.0.0
screeninfo==0.8.1
skia-pathops==0.9.2
srt==3.5.3
svgelements==1.9.6
tqdm==4.70.1
```

### Composants natifs et vidéo

| Composant | Version observée | Vérification |
| --- | --- | --- |
| Manim Community | 0.22.1 | CLI et import depuis `.venv/Lib/site-packages/manim` |
| pycairo / Cairo | 1.29.2 / 1.18.6 | Surface native et rendus géométriques |
| ManimPango / Pango | 0.7.1 / 1.58.2 | Objets Text et textes visibles dans les vidéos |
| PyAV | 19.0.2 | Encodage H.264 et décodage de tous les frames des MP4 |
| libavcodec | 63.1.102 | Bibliothèque embarquée exposée par PyAV |
| libavformat | 63.1.102 | Bibliothèque embarquée exposée par PyAV |
| libavutil | 61.1.102 | Bibliothèque embarquée exposée par PyAV |
| libswscale | 10.1.102 | Bibliothèque embarquée exposée par PyAV |

Les codecs `libx264` en écriture et `h264` en lecture sont disponibles. Manim utilise
PyAV pour ces rendus : les deux MP4 ont été encodés et décodés sans exécutable
FFmpeg externe. Aucun outil vidéo système supplémentaire n'a été nécessaire.
Les dépendances OpenGL sont transitives de Manim ; le renderer utilisé reste Cairo.

### Outils externes et LaTeX

Les recherches ont utilisé `Get-Command`, `where.exe`, les emplacements usuels
MiKTeX/TeX Live/FFmpeg/Ghostscript et les entrées de désinstallation du registre.

| Outil | État observé | Version / chemin |
| --- | --- | --- |
| latex, pdflatex, xelatex | Non détectés | Indisponibles |
| dvisvgm | Non détecté | Indisponible |
| MiKTeX, TeX Live et leurs outils | Aucune installation détectée | Indisponibles |
| ffmpeg, ffprobe | Non détectés ; non nécessaires aux rendus réalisés | Indisponibles |
| Ghostscript | Non détecté ; non nécessaire aux deux rendus réalisés | Indisponible |
| winget | Non disponible dans le PATH ; sondage de l'alias WindowsApps refusé | Version non vérifiée |

L'absence de résultat signifie « non détecté dans les emplacements contrôlés »,
et non une recherche exhaustive de tout le disque.

Le template réellement fourni par Manim 0.22.1 a été inspecté :

```latex
\documentclass[preview]{standalone}
\usepackage[english]{babel}
\usepackage{amsmath}
\usepackage{amssymb}
```

Il utilise `latex` pour produire un `.dvi`, puis `dvisvgm` pour produire le SVG.
Les paquets à prévoir pour ce template incluent `standalone`, `preview`,
`babel`/`babel-english`, `amsmath` et `amsfonts` (qui fournit `amssymb`), ainsi que
`dvisvgm` et leurs dépendances gérées par la distribution. Leur présence ne peut
pas être testée avant installation de LaTeX ; aucun paquet manquant individuel
n'a donc été diagnostiqué au-delà de l'absence de distribution et d'exécutables.
Aucune option d'exécution shell non restreinte n'a été activée.

#### Action manuelle nécessaire pour débloquer MathTex

La section 8 de la demande utilisateur interdit toute installation système,
acceptation de conditions ou modification persistante sans autorisation explicite.
Ces opérations n'ont donc pas été exécutées automatiquement.

1. Télécharger le **Basic MiKTeX Installer Windows x64** depuis
   [le site officiel](https://miktex.org/download). Le fichier affiché lors de la
   consultation était `basic-miktex-25.12-x64.exe` ; reprendre le lien officiel
   courant plutôt qu'un miroir tiers ou un fichier de provenance inconnue.
2. Lancer l'installateur et lire/accepter personnellement les conditions si vous
   êtes d'accord. Choisir l'installation privée **Only for me**, sans installation
   partagée ni élévation administrateur.
3. Choisir une installation de base, sans distribution complète. Pour les paquets
   manquants, conserver **Ask me first** pour examiner chaque demande.
4. Ne pas modifier le PATH global pour ce projet. Une fois l'installation terminée,
   identifier le dossier contenant `latex.exe` et `dvisvgm.exe`. Ajouter si nécessaire
   ce dossier uniquement au PATH du terminal courant :

```powershell
# Adapter au dossier réellement installé et contrôlé.
$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
Get-Item (Join-Path $texBin 'latex.exe'), (Join-Path $texBin 'dvisvgm.exe')
$env:PATH = $texBin + ';' + $env:PATH
latex --version
dvisvgm --version
```

Ces commandes sont la procédure à exécuter après l'installation ; les versions
LaTeX n'ont pas été vérifiées à ce stade. Identifier et autoriser les paquets
supplémentaires avec MiKTeX Console si le journal de compilation en demande.
Ne pas activer `--shell-escape` ni installer un second TeX en parallèle.

### Configuration locale du projet

`manim.cfg`, à la racine, définit Cairo, MP4, le fond `#0B1220`, **854 × 480 à
30 FPS**, `manim/media/`, les journaux locaux et la verbosité INFO. Aucune
configuration globale de Manim n'a été modifiée.

Utiliser `--config_file manim.cfg` dans les commandes depuis la racine. L'option
`-ql` a produit 15 FPS lors du premier essai : les paramètres CLI remplacent la
configuration. Le rendu de validation a donc été relancé sans cette option.
Les deux vidéos finales mesurent bien 854 × 480 à 30 FPS. Leur fond a aussi été
contrôlé sur les pixels décodés et les journaux locaux ne sont pas vides.

Une qualité finale **1920 × 1080 à 30 FPS** pourra être demandée plus tard avec
`-r 1920,1080 --fps 30`. Aucun rendu final académique n'a été réalisé ici.

Le dossier local `manim/` n'a pas de `__init__.py` et aucun `manim.py` local
n'existe ; l'origine de l'import confirme que la bibliothèque installée est utilisée.

### Scènes et commandes de validation

```powershell
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/geometry_test.py GeometryTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/math_test.py MathFormulaTest
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg manim/smoke_tests/plot_test.py RegressionPlotTest
```

- `GeometryTest` : cercle, transformation en carré, Text et disparition, 5 s.
- `MathFormulaTest` : trois vrais MathTex, apparition et transformations, durée
  prévue 8 s ; aucun remplacement Unicode pour contourner LaTeX.
- `RegressionPlotTest` : axes, cinq observations fictives, droite fixée et trois
  résidus, 7 s ; aucune donnée réelle ni estimation de coefficients.

| Scène | Code | Rendu mesuré | MP4 sous `manim/media/videos/` | Taille | Résolution / FPS | Durée | Frames décodées | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| GeometryTest | 0 | 2,604 s | `geometry_test/480p30/GeometryTest.mp4` | 49 986 octets | 854 × 480 / 30 | 5 s | 150 | PASS |
| MathFormulaTest | 1 | 2,054 s | Aucun | — | — | — | — | BLOCKED |
| RegressionPlotTest | 0 | 2,533 s | `plot_test/480p30/RegressionPlotTest.mp4` | 95 699 octets | 854 × 480 / 30 | 7 s | 210 | PASS |

Les durées de rendu correspondent aux exécutions mesurées sur cette machine ;
le rendu graphique corrigé a réutilisé les segments valides déjà mis en cache.
Elles ne constituent pas un benchmark.

Les deux MP4 ont été entièrement décodés avec PyAV. Quatre images ont réellement
été inspectées : géométrie à 1 et 3,5 s ; graphique à 0,75 et 5 s. Les éléments
sont lisibles, entièrement visibles et sans découpe constatée. Les images et
journaux sont conservés dans `manim/media/validation/`. Aucune image de formule
n'a pu être inspectée, puisqu'aucun SVG ou MP4 MathTex n'a été produit.

Le rendu MathTex a réellement été tenté : la création du premier MathTex s'arrête
sur `FileNotFoundError: [WinError 2]`, lors de l'appel à `latex`. Un fichier source
`.tex` a été généré, mais cela ne valide ni la compilation LaTeX ni la conversion
SVG. Les trois formules restent à rendre et à inspecter après configuration.

Les caractéristiques et commandes exactes figurent aussi dans
`reports/manim_render_validation.json`.

### Tests et non-régression

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
.\.venv\Scripts\python.exe -m pip check
```

Résultat : **23 passed, 2 failed** en 5,38 s ; code pytest **1**. Les 15 tests
antérieurs passent toujours. Les huit nouveaux contrôles d'import, classes,
géométrie, Cairo/Pango et codecs passent. Les deux échecs explicites concernent
uniquement les exécutables `latex` et `dvisvgm` absents. Aucun test n'a été masqué
ou marqué artificiellement réussi. Les rendus restent séparés des tests unitaires.

`pip check` : code **0**, `No broken requirements found.`. Les sorties complètes
sont conservées à la fin du présent document.

### Corrections et limitations

- Résolution wheels uniquement bloquée par `srt` : exception limitée à sa source
  Python pure officielle, sans changer les paquets existants.
- Premier rendu géométrique à 15 FPS avec `-ql` : invocation corrigée pour prendre
  explicitement la configuration locale à 30 FPS ; l'essai à 15 FPS a été supprimé.
- Le premier graphique utilisait `VGroup(*self.mobjects)` pour sa disparition ;
  un objet auxiliaire non vectoriel de la scène provoquait un TypeError. La
  disparition cible désormais explicitement les éléments visibles ; le nouveau
  rendu réussit. Le journal initial est conservé dans les médias ignorés.
- Sondage de l'alias winget WindowsApps refusé : aucune élévation demandée ; winget
  n'était pas nécessaire aux installations autorisées.
- LaTeX absent : compilation, SVG des formules, troisième MP4 et validation visuelle
  des formules restent **BLOCKED**. L'étape entière ne peut pas être déclarée PASS.

### Reproduction sur un autre Windows x64

Disposer d'un Python 3.13 compatible, idéalement 3.13.15, et créer un venv neuf
uniquement sur l'autre ordinateur. Ne pas copier `.venv` ni modifier celui-ci.

```powershell
& 'C:\chemin\vers\python.exe' -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --dry-run --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m pip --isolated --disable-pip-version-check install --only-binary=:all: --no-binary=srt --no-cache-dir --index-url https://pypi.org/simple -r requirements-lock.txt
.\.venv\Scripts\python.exe -m manim --version
.\.venv\Scripts\python.exe -m pip check
```

Configurer séparément MiKTeX avec l'accord de l'utilisateur, vérifier `latex` et
`dvisvgm`, puis lancer les trois commandes de rendu et les tests. La reproduction
complète inclut le décodage des MP4 et l'inspection des images ; une installation
pip seule ne suffit pas à valider MathTex. Le fichier lock est un instantané de
versions Windows/Python, sans hachages ni garantie universelle entre plateformes.

### Périmètre et fichiers générés

Les médias et leurs journaux restent locaux et ignorés par la règle existante
`/manim/media/`. Les scripts, `manim.cfg`, les tests et les rapports JSON sont
suivables par Git. Les `.gitkeep` préexistants sont conservés.

Les 21 règles permanentes AGENTS ont été comparées à leur état initial et sont
inchangées. Les versions et métadonnées de l'installation source sont inchangées.
Les fichiers de `data`, `models`, `notebooks`, `application` et `src` sont identiques
à leur état initial. Aucun dataset, modèle, notebook académique, application métier
ou animation définitive n'a été créé. Aucun commit, dépôt distant ou changement
global n'a été effectué. Aucun processus de rendu lancé par cette validation ne
reste actif.

### Sorties complètes

#### pytest après installation

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 25 items

tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [  4%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [  8%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 12%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 16%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 20%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 24%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 28%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 32%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 36%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 40%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 44%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 48%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 52%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 56%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 60%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 64%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 68%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 72%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 76%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 80%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 84%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 88%]
tests/test_manim_environment.py::test_video_components PASSED            [ 92%]
tests/test_manim_environment.py::test_latex_executable_available[latex] FAILED [ 96%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] FAILED [100%]

================================== FAILURES ===================================
___________________ test_latex_executable_available[latex] ____________________

executable_name = 'latex'

    @pytest.mark.parametrize("executable_name", ["latex", "dvisvgm"])
    def test_latex_executable_available(executable_name):
        """Un outil LaTeX manquant est un échec explicite, jamais un succès simulé."""
>       assert shutil.which(executable_name), (
            f"Environnement Manim incomplet : {executable_name} introuvable. "
            "Configurer une distribution LaTeX et son PATH de processus ; "
            "voir docs/manim_setup.md."
        )
E       AssertionError: Environnement Manim incomplet : latex introuvable. Configurer une distribution LaTeX et son PATH de processus ; voir docs/manim_setup.md.
E       assert None
E        +  where None = <function which at 0x000002A42A2025C0>('latex')
E        +    where <function which at 0x000002A42A2025C0> = shutil.which

tests\test_manim_environment.py:57: AssertionError
__________________ test_latex_executable_available[dvisvgm] ___________________

executable_name = 'dvisvgm'

    @pytest.mark.parametrize("executable_name", ["latex", "dvisvgm"])
    def test_latex_executable_available(executable_name):
        """Un outil LaTeX manquant est un échec explicite, jamais un succès simulé."""
>       assert shutil.which(executable_name), (
            f"Environnement Manim incomplet : {executable_name} introuvable. "
            "Configurer une distribution LaTeX et son PATH de processus ; "
            "voir docs/manim_setup.md."
        )
E       AssertionError: Environnement Manim incomplet : dvisvgm introuvable. Configurer une distribution LaTeX et son PATH de processus ; voir docs/manim_setup.md.
E       assert None
E        +  where None = <function which at 0x000002A42A2025C0>('dvisvgm')
E        +    where <function which at 0x000002A42A2025C0> = shutil.which

tests\test_manim_environment.py:57: AssertionError
=========================== short test summary info ===========================
FAILED tests/test_manim_environment.py::test_latex_executable_available[latex]
FAILED tests/test_manim_environment.py::test_latex_executable_available[dvisvgm]
======================== 2 failed, 23 passed in 5.38s =========================
```

#### pip check après installation

```text
No broken requirements found.
```


> Publication GitHub : chemins personnels remplacés par des chemins relatifs, `%LOCALAPPDATA%` ou `<PYTHON_SOURCE_ENV>`. Les sorties historiques conservent leurs résultats ; ces marqueurs ne sont pas des commandes à exécuter.
