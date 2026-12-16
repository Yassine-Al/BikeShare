# Phase 10 — animations mathématiques définitives

**Statut : PASS.** Validation du 16 décembre 2026. Quatre scènes Cairo rendues,
prévisualisées, décodées intégralement et inspectées sur leurs images clés.
Compilation silencieuse facultative également produite. Arrêt après cette phase,
sans PowerPoint définitif, montage de soutenance ou audit final du projet.

## A. Périmètre et environnement

Python 3.13.15 de .venv, Manim Community 0.22.1, Cairo, PyAV 19.0.2 et MiKTeX
25.12 existants. PATH MiKTeX ajouté uniquement au processus de rendu et de tests.
Aucune installation ni modification de dépendance, de configuration globale ou
de manim.cfg. Les 21 règles permanentes AGENTS sont conservées ; seul son périmètre
autorise désormais la phase 10.

## B. Quatre scènes

| Source et classe | Contenu |
| --- | --- |
| manim/scenes/linear_regression.py — LinearRegressionScene | Points synthétiques, droite illustrative, pente/intercept, régression multiple et matrice |
| manim/scenes/mean_squared_error.py — MeanSquaredErrorScene | Erreurs signées, carrés à échelle isotrope, moyenne et coût recalculé pendant le déplacement |
| manim/scenes/gradient_descent.py — GradientDescentScene | Gradients batch exacts, mise à jour simultanée, parabole pédagogique et deux taux calculés |
| manim/scenes/model_convergence.py — ModelConvergenceScene | Historiques V1/V2 sauvegardés, sélection validation et test figé clairement séparés |

manim/common.py partage uniquement l'identité visuelle, les calculs illustratifs,
la lecture des historiques et le contrôle des marges/durées. Aucun __init__.py
dans manim ; le package installé reste utilisé. Typographie Arial et MathTex,
fond #0B1220, blanc, bleu #60A5FA, turquoise #2DD4BF, orange #FB923C et gris #94A3B8.

## C. Vidéos mesurées

Tous les fichiers sont sous video/animations/, en MP4 H.264, sans piste audio,
ratio 16:9. Les fréquences indiquées sont les fractions réelles 30/1 lues par PyAV.

| Fichier | Durée | Résolution | FPS | Images décodées | Taille exacte (octets) | Statut |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| 01_linear_regression.mp4 | 20 s | 1920 × 1080 | 30 | 600 | 962071 | PASS |
| 02_mean_squared_error.mp4 | 25 s | 1920 × 1080 | 30 | 750 | 1062436 | PASS |
| 03_gradient_descent.mp4 | 35 s | 1920 × 1080 | 30 | 1050 | 1743104 | PASS |
| 04_model_convergence.mp4 | 30 s | 1920 × 1080 | 30 | 900 | 1641263 | PASS |
| bikeshare_math_complete.mp4 | 110 s | 1920 × 1080 | 30 | 3300 | 5406089 | PASS |

Les quatre scènes totalisent exactement 110 s / 3300 images. Tous les rendus
ont retourné 0. Prévisualisations initiales : 854 × 480 à 15 FPS. Après corrections
visuelles, rendus définitifs 1080p30 ; segments vidéo recalculés avec
--disable_caching. Le cache des glyphes/MathTex a pu être réutilisé lors des
relances corrigées ; aucun ancien rendu scientifique ne sert de substitut.

La compilation utilise scripts/assemble_manim_clips.py et les bibliothèques PyAV
existantes. Aucun réencodage : le SHA-256 de la suite des paquets H.264 est identique
avant/après assemblage :

```text
b81daa0c7742bdb1c4c6193322efed8539bdc087f91ce2ae93641d4c0a127550
```

Les 3300 timestamps de présentation du fichier combiné sont régulièrement espacés
de 1/30 s, sans rupture aux jonctions. Les métadonnées mesurées et chemins relatifs
des captures sont conservés dans reports/figures/manim/video_properties.json et
combined_properties.json.

## D. Inspection visuelle réellement effectuée

24 PNG 1920 × 1080 réellement extraits dans reports/figures/manim/ et quatre
planches de six images. Pour chaque scène : début, milieu, fin et moments
mathématiques critiques. Les quatre planches ont été inspectées ; quatre PNG
critiques ont aussi été ouverts séparément à pleine résolution.

| Préfixe PNG | Temps locaux effectivement extraits |
| --- | --- |
| 01_linear_regression_01 à _06 | 0 ; 6 ; 10 ; 14.5 ; 18.5 ; 19.9 s |
| 02_mean_squared_error_01 à _06 | 0 ; 5.5 ; 8.5 ; 12 ; 16.5 ; 24.9 s |
| 03_gradient_descent_01 à _06 | 0 ; 6 ; 14 ; 18.5 ; 25.5 ; 34.9 s |
| 04_model_convergence_01 à _06 | 0 ; 6.5 ; 12 ; 16 ; 22 ; 29.9 s |

Formules et nombres présents, lisibles et cadrés ; aucune coupure ou intersection
indésirable constatée sur ces images. Les états partiellement écrits ou en fondu
à certains temps intermédiaires sont intentionnels. Les éléments principaux
font aussi l'objet d'assertions de cadrage pendant les rendus.

**Limite précise :** décodage intégral des fichiers, mais inspection visuelle
sur images clés, pas visionnage continu intégral des 110 secondes. La cadence,
les timestamps réguliers et les états des transitions ont été contrôlés ; cela
ne constitue pas une appréciation visuelle continue de toute la fluidité.

## E. Formules et calculs vérifiés

- Droite synthétique : w=0.9, b=1 ; la pente est contrôlée entre x=1 et x=3.
  Aucun ajustement sur BikeShare, ni prétention de meilleure droite sur ces points.
- Modèle multiple : y_hat_i = somme_j(w_j x_ij)+b ; forme matricielle
  y_hat = Xw+b1. Le vecteur de uns explicite le broadcasting du biais scalaire.
- MSE : J = moyenne((y_hat−y)²), sans facteur 1/2.
  Observations synthétiques x=[1,2,3], y=[1,3.5,2.5].
  Droite initiale 0.5x+0.5 : erreurs [0,−2,−0.5], carrés [0,4,0.25],
  **MSE = 17/12 = 1.4166666666666667**.
  Droite finale 0.75x+0.75 : erreurs [0.5,−1.25,0.5], carrés
  [0.25,1.5625,0.25], **MSE = 11/16 = 0.6875**.
  Les carrés et coûts évoluent à partir des mêmes paramètres que la droite.
  Le coût est affiché avec quatre décimales ; les aires avec deux.
- Gradients : e=Xw+b1−y ; dw=(2/m)Xᵀe ; db=(2/m)somme(e).
  w←w−alpha·dw et b←b−alpha·db utilisent le même état avant mise à jour.
  Comparaison réelle avec compute_loss/compute_gradients de la classe NumPy,
  sans appeler fit.
- Parabole pédagogique explicitement distincte : J_s(theta)=theta², gradient 2theta.
  theta initial=2, alpha=0.25 : [2,1,0.5,0.25,0.125,0.0625,0.03125,0.015625].
  Alpha=1.1 : [2,−2.4,2.88], coûts [4,5.76,8.2944], arrondis à l'écran.
  Les points animés suivent réellement ces mises à jour ; aucun résultat de modèle
  réel n'est attribué à la parabole simplifiée.
- Le R² brut n'est présenté ni comme une précision ni comme un pourcentage
  de prédictions correctes. Le clipping est explicitement max(0, raw).

## F. Origine de la convergence réelle

Lecture des trials sélectionnés dans reports/training_summary.json, avec vérification
de leurs coûts contre chaque loss_history_ rechargé de models/trained/v1.json
et v2.json. Les empreintes du registre et de la sélection sont vérifiées avant
le rendu. Aucune matrice n'est utilisée pour réentraîner ou choisir un nouveau modèle.

| Valeur réelle | V1 | V2 |
| --- | ---: | ---: |
| Features / paramètres | 11 / 12 | 56 / 57 |
| Longueur historique, état initial inclus | 15487 | 17574 |
| Mises à jour | 15486 | 17573 |
| MSE initiale | 48863.34506289567 | 48863.34506289567 |
| MSE train finale | 15179.166485995787 | 5403.782367173564 |
| MAE validation brute | 142.74449963591792 | 98.82475410816173 |
| Points exacts retenus pour le graphique | 316 | 318 |

Sous-échantillonnage déterministe des indices, dense au début, sans lissage.
L'état initial 0 et l'état final 15486/17573 sont toujours inclus. Les segments
relient les véritables couples indice/coût ; la coordonnée horizontale est
log10(indice+1), avec graduations d'itérations réelles explicitement libellées.

V2 sélectionné sur validation avant test. Les cartes test lisent exclusivement
reports/evaluation_summary.json : MAE brute 101.12405954646, R² brut
0.5739513667051732, MAE après clipping 98.56381924102361.
V2 reste linéaire en coefficients avec indicateurs horaires et interactions
hr × workingday. Aucun ajustement, refit ou choix après test.

Empreintes des sources conservées :

```text
reports/training_summary.json
fcf7ce0490b6a2c69a06dbb137c8753cd94b1463de4ce2a78f43aaae1c526b46
reports/evaluation_summary.json
2e2a48f595c72db297ac53289b6d5aa180568d51743701cdfea2b044ad0ce616
models/trained/v1.json
934af2d07cfeb72196972aaca21876a746b5125be40da5efa49a6e2dd9e41e26
models/trained/v2.json
cf05939d0387eb8af7fbebbdd044effa8d861de3dc20878ab247f10d803c6384
```

## G. Narration

presentation/manim_narration.md : anglais simple, traduction française,
repères locaux/globalisés, prononciation des formules et transitions.
**202 mots anglais** pour 110 s, environ 110 mots/minute en moyenne.
Par scène : 41, 48, 60 et 53 mots, soit environ 123, 115, 103 et 106 mots/minute.
Ces débits sont calculés sur le texte, sans enregistrement vocal ni mesure d'un
orateur réel. Aucune piste audio ou voix artificielle produite.

## H. Tests réellement exécutés

```powershell
$texBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
$env:PATH = $texBin + ';' + $env:PATH
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.phase10-validation/full-tmp -o cache_dir=.venv/.phase10-validation/full-cache
# 248 passed in 26.68s
.\.venv\Scripts\python.exe -m pip check
# No broken requirements found.
```

235 anciens tests conservés et réussis, **13 nouveaux cas** dans
tests/test_manim_scenes.py : MSE exacte, carrés/gradients, deux trajectoires,
deux historiques réels, trois cas de sous-échantillonnage, quatre fichiers vidéo
avec décodage intégral et contrôle résolution/codec/FPS/durée/nombre d'images.
Aucun skip, xfail ou test supprimé. Le fichier combiné a été décodé et contrôlé
séparément, y compris ses timestamps et paquets compressés.

Les options basetemp/cache_dir désignent uniquement le dossier temporaire de cette
validation ; les omettre pour les lancements habituels après nettoyage.

## I. Problèmes et corrections

1. Prévisualisation MSE : une opacité globale rendait les carrés opaques et
   masquait leurs valeurs orange. Correction limitée aux carrés nuls, fond des
   autres carrés conservé à 20 %, nombres désormais lisibles. Légende et note
   finale réorganisées pour éviter leur intersection.
2. Ajout d'une légende V1/V2 dès l'apparition du graphique scientifique.
3. Premiers rendus finaux : 599/749/1049 images au lieu de 600/750/1050.
   Cause identifiée dans la pause finale : erreur flottante cumulée avant
   troncature des frames statiques. Arrondi du nombre d'images restant, puis
   nouvelle génération des trois clips. Les fichiers définitifs ont exactement
   les durées et nombres d'images requis ; aucun test assoupli pour les accepter.
4. Aucun problème LaTeX, DLL ou codec pendant les rendus. Aucun nouvel outil installé.

Les médias des étapes précédentes sont conservés. La revue visuelle Streamlit
restante des phases 8–9 n'entre pas dans la présente validation Manim.

## J. Intégrité et fichiers

Snapshot SHA-256 avant modification de 168 fichiers permanents et de 21 anciens
clips/segments vidéo. **166 fichiers existants protégés inchangés**, dont toute
l'application, les données, matrices, préprocesseurs, modèles, rapports scientifiques,
notebooks, tests antérieurs et manim.cfg. Seuls README.md et le périmètre AGENTS.md
sont modifiés parmi les fichiers existants. Les 21 anciens MP4/segments sont
inchangés ; les 147 distributions, dont les **146 versions applicatives verrouillées**,
restent identiques à l'état initial. Aucun entraînement, commit, staging ou distant.

Nouveaux livrables : cinq sources dans manim/ (common et quatre scènes),
tests/test_manim_scenes.py, scripts/assemble_manim_clips.py,
presentation/manim_narration.md, ce rapport, les 24 PNG/quatre planches/deux JSON
de propriétés sous reports/figures/manim/ et les cinq MP4 sous video/animations/.
Un .gitkeep conserve ce dernier dossier ; les MP4 restent ignorés par Git.

Nettoyage final exécuté : aucun processus de rendu/validation de cette phase
restant ; dossier exclusif .venv/.phase10-validation supprimé après vérification
du chemin absolu et de l'absence de liens. Les cinq MP4, 24 captures et quatre
planches définitives sont conservés. Aucun fichier préexistant supprimé.

## K. Reproduction

La procédure PowerShell complète figure dans la section « Animations mathématiques
définitives — phase 10 » de README.md : ajout temporaire du PATH si nécessaire,
création de video/animations/, options explicites Cairo/MP4/1080p30 et quatre
commandes avec classes et noms de sortie exacts. Pour prévisualiser, choisir
854 × 480 à 15 FPS et un dossier distinct avant les rendus définitifs.

Exemple de commande finale, depuis la racine :

```powershell
$animationDir = (Resolve-Path video/animations).Path
.\.venv\Scripts\python.exe -m manim --config_file manim.cfg --renderer=cairo --format=mp4 --disable_caching -r 1920,1080 --fps 30 --output_file (Join-Path $animationDir '01_linear_regression.mp4') manim/scenes/linear_regression.py LinearRegressionScene
.\.venv\Scripts\python.exe scripts/assemble_manim_clips.py
```

Le script d'assemblage refuse d'écraser une compilation existante. Les vidéos
individuelles et les images extraites sont les livrables définitifs à conserver.
