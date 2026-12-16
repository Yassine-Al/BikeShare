# Validation des phases 4 et 5 — régression NumPy

Date UTC : 2026-12-16T12:13:15.222975+00:00. Statut global : **PASS**.
Les expériences et métriques ci-dessous sont **exclusivement synthétiques**.

## A. Statut et périmètre

Fondements mathématiques : PASS. Implémentation et vérifications : PASS.
Aucun ajustement des véritables V1/V2, aucune évaluation finale ou application.
Le nettoyage final est détaillé dans le JSON ; le statut global en tient compte.

## B. Architecture et API

`src/linear_regression.py` : NumPy et bibliothèque standard uniquement ; classe
LinearRegressionScratch. API fit(X,y,feature_names=None), predict, compute_loss,
compute_gradients, get_params, save/load JSON 1.0. Paramètres explicites optionnels
pour évaluer coût/gradient avant fit. coef_/intercept_, n_iter_, converged_,
stop_reason_, failed_iteration_, historiques de coût et norme du gradient.
X 2D non vide, y strictement (m,), réels finis ; contrôle des dimensions et
hyperparamètres. Entrées conservées ; chaque fit réinitialise l'état à zéro.

## C. Calculs et arrêt

Prédictions = X @ w + b ; e = prédictions − y ; J = mean(e²), sans facteur 1/2.
dw = (2/m) X.T @ e ; db = (2/m) sum(e).
Les mises à jour w−alpha*dw et b−alpha*db utilisent le même état précédent.
Convergence : norme L2 de [dw,db] <= tolerance. max_iterations n'est pas une
convergence. L'historique inclut l'initial puis chaque état accepté ; le dernier
coût correspond aux paramètres finaux. Non-finitude et explosion du coût sont
explicites ; les prédictions ne sont ni arrondies ni écrêtées.
La dérivation, convexité, standardisation et le conditionnement sont expliqués dans
[la documentation](../docs/linear_regression_math.md).

## D. Gradient checking indépendant

Différences centrées, epsilon=1e-6 ; objectif NumPy indépendant dans le module de
tests. Tous les poids et le biais sont contrôlés ; atol=1e-6, rtol=1e-5.
Erreur relative L2 = norme(différence)/(norme(analytique)+norme(numérique)),
avec dénominateur plancher 1e-12. Graine des configurations : 4505.

| Forme X | Erreur absolue maximale | Erreur relative L2 | Statut |
| --- | ---: | ---: | --- |
| (5,3) | 1.781e-10 | 5.350e-11 | PASS |
| (7,2) | 7.537e-10 | 1.188e-10 | PASS |
| (4,1) | 5.660e-10 | 3.585e-11 | PASS |

## E. Solutions connues et référence

Alpha=0.1, maximum 5000 mises à jour, tolerance=1e-10. Solutions identifiables ;
tolérance paramétrique du test 1e-7. Chacun atteint gradient_tolerance.

| Cas | Attendu | Obtenu (arrondi d'affichage) | MSE | Itérations | Statut |
| --- | --- | --- | ---: | ---: | --- |
| simple | [3.0], b=5 | [3.0], b=4.99999999996 | 2.007e-21 | 114 | PASS |
| multiple | [2.0, -4.0, 3.0], b=7 | [1.99999999999, -3.99999999998, 2.99999999999], b=6.99999999997 | 1.641e-21 | 117 | PASS |

Référence lstsq **uniquement dans tests/test_linear_regression.py** : données
bruitées synthétiques (60,4), graine 4506, rang augmenté 5/5. MSE descente et
référence : 0.00724786033861695 ; écart MSE mesuré
0.000e+00. Écart maximal des coefficients/biais
7.436e-11, des prédictions 1.322e-10.
Descente convergée en 392 mises à jour.
À alpha=1, le notebook détecte la divergence à la tentative 18 ; à alpha=1e-30,
400 mises à jour stagnantes ne sont pas déclarées convergées.
Les tests vérifient aussi l'overflow à alpha=1e308 et sur entrées finies extrêmes.

## F. Dimensions conceptuelles V1/V2

Matrices entièrement fictives, graine 4511 ; alpha=.05, tolerance=1e-9.
Une seule observation donne toujours un vecteur (1,).

| Forme fictive | MSE | Erreur poids maximale | Itérations | Statut |
| --- | ---: | ---: | ---: | --- |
| 64 × 11 | 6.066e-19 | 7.765e-10 | 521 | PASS |
| 244 × 56 | 9.364e-19 | 7.072e-10 | 726 | PASS |

## G. Sérialisation et reproductibilité

PASS : égalité exacte des prédictions avant/après JSON temporaire, avec et sans
historique des paramètres ; conservation des noms et hyperparamètres. Altération
du contenu et incohérence de dimensions rejetées. Aucun pickle. Deux fits depuis
zéro donnent exactement les mêmes poids, biais et historique ; refit vérifié.
Aucun fichier de modèle prédictif n'est conservé dans models/.
Le SHA-256 détecte les altérations accidentelles, sans authentifier l'auteur.

## H. Notebook et figures

[Notebook 03](../notebooks/03_linear_regression_from_scratch.ipynb) : kernel
bikeshare-demand, 6 cellules de code exécutées, zéro sortie d'erreur,
nbformat valide ; aucun chargement de données BikeShare. Kernel lié à 127.0.0.1.

- [01_simple_initial_final.png](figures/linear_regression/01_simple_initial_final.png) : 2948 × 1474, 300 DPI ; rendu inspecté, empreinte égale à l'image du notebook.
- [02_cost_and_gradient_history.png](figures/linear_regression/02_cost_and_gradient_history.png) : 3551 × 1474, 300 DPI ; rendu inspecté, empreinte égale à l'image du notebook.
- [03_loss_landscape_trajectory.png](figures/linear_regression/03_loss_landscape_trajectory.png) : 2853 × 2063, 300 DPI ; rendu inspecté, empreinte égale à l'image du notebook.
- [04_learning_rate_comparison.png](figures/linear_regression/04_learning_rate_comparison.png) : 3842 × 1474, 300 DPI ; rendu inspecté, empreinte égale à l'image du notebook.

## I. Commandes et tests

Les commandes exactes et sorties capturées sont conservées dans le JSON.
Les options basetemp/cache_dir confinent les temporaires dans .venv ; elles ne
désactivent aucun test. Le PATH MiKTeX n'est ajusté que pour le processus courant.

| Commande logique | Code de sortie | Statut |
| --- | ---: | --- |
| notebook | 0 | PASS |
| pytest | 0 | PASS |
| pip_check | 0 | PASS |
| dataset_audit | 0 | PASS |

```text
pytest tests -v : 194 passed in 12.88s
182 tests antérieurs + 12 nouveaux ; 0 échec, aucun skip/xfail.
python -m pip check : No broken requirements found.
```

Audit dataset permanent : PASS, avec les quatre avertissements documentaires
historiques ; aucune sortie d'ancienne phase n'est régénérée.

## J. Livrables

Classe, tests, documentation mathématique, notebook 03, quatre PNG et les deux
rapports présents. README actualisé ; seul le périmètre d'AGENTS a changé.
Pas de nouveau script métier d'entraînement, commit ou dépôt distant.

## K. Difficultés et limites

Aucun échec dans la validation complète. Avertissements Jupyter Windows :
adaptation Proactor par thread selector et transport TCP sans chiffrement ;
liaison loopback explicitement contrôlée, kernel arrêté, aucune sécurité désactivée.
Le taux et la tolérance restent dépendants des échelles ; le rang complet ne
garantit pas un bon conditionnement. Aucun hyperparamètre BikeShare choisi.

## L. Intégrité et clôture

SHA-256 : **99 fichiers antérieurs protégés identiques**, dont les cinq
sources brutes, toutes les matrices préparées, les préprocesseurs, frontières,
anciens notebooks, tests et rapports. Les 21 règles permanentes sont identiques.
12 dépendances directes et 146 paquets applicatifs conformes au lock, à
l'inventaire Manim précédent et au relevé initial ; toutes dans .venv.
Git : zéro commit, distant et entrée d'index ; nouveaux livrables suivables.
Arrêt après les phases 4 et 5 ; aucun véritable modèle BikeShare entraîné.

Nettoyage final : PASS ; seuls les temporaires de cette validation ont disparu.
Empreintes et versions verrouillees reverifiees apres nettoyage : PASS.
Incident de finalisation : un marqueur accentue dans une commande Python via
PowerShell a ete altere par son encodage stdin et a provoque AssertionError.
Commande corrigee avec points de code Unicode ; prefixe AGENTS identique confirme,
sans modification des sources ou des regles permanentes.
