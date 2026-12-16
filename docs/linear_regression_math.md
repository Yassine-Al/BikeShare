# Régression linéaire from scratch — phases 4 et 5

## Modèle simple puis multiple

Une droite prédit $\hat y=wx+b$. La pente w indique la variation de la prédiction
pour une unité de x ; b est la valeur prédite à x=0. Exemple **synthétique** :
w=3, b=5, x=2 donnent 11. Ce n'est pas une prédiction BikeShare.

Avec n colonnes, $\hat y_i=\sum_{j=1}^{n}w_jx_{ij}+b$.
X a la forme (m,n), w (n,), y (m,) et b est un scalaire. Le produit `X @ w`
combine chaque ligne avec les poids et produit (m,) ; le broadcasting de b
ajoute ce même scalaire aux m éléments. **y de forme (m,1) est refusé** : le
soustraire à (m,) pourrait produire à tort une matrice (m,m).
Les représentations BikeShare auront conceptuellement n=11 et n=56, sans biais
dans X ; aucun de leurs véritables coefficients n'est ajusté ici.

## MSE et dérivation progressive

Noter $e_i=\hat y_i-y_i$. Le coût utilisé partout est

$$J(w,b)=\frac{1}{m}\sum_{i=1}^{m}e_i^2.$$

Il n'y a **aucun facteur 1/2**. Le carré évite la compensation des signes et
pénalise davantage les erreurs de grande amplitude. Le coût s'exprime en unités
de cible au carré ; il peut être sensible aux valeurs extrêmes.
Par dérivation en chaîne : $\partial e_i/\partial w_j=x_{ij}$ et
$\partial e_i/\partial b=1$, donc

$$\frac{\partial J}{\partial w_j}=\frac{1}{m}\sum_i 2e_i x_{ij},\qquad
\frac{\partial J}{\partial b}=\frac{1}{m}\sum_i 2e_i.$$

En assemblant les n dérivées :

$$dw=\frac{2}{m}X^T(Xw+b-y),\qquad db=\frac{2}{m}\sum_i e_i.$$

Dimensions : X.T (n,m) fois e (m,) donne dw (n,) ; db reste scalaire. Le
facteur **2** découle du carré et doit être conservé avec cette définition de J.

## Descente de gradient batch

$$w^{(t+1)}=w^{(t)}-\alpha dw^{(t)},\qquad
b^{(t+1)}=b^{(t)}-\alpha db^{(t)}.$$

Les deux gradients sont calculés avec le **même état t**, avant toute mise à jour.
Chaque gradient utilise les m observations ; les calculs sont vectorisés, seule
la boucle d'optimisation parcourt les itérations. Initialisation déterministe :
w=0 et b=0 à chaque fit, sans warm start. Aucun régularisateur ou solveur direct.
Le taux alpha est fini et positif. Trop petit : progrès très lent ou pas de
changement visible en précision machine ; trop grand : oscillation ou divergence.
Tous les taux positifs ne garantissent pas une diminution monotone.

Critère : $\Vert[dw,db]\Vert_2\leq tolerance$, évalué à l'état courant, y compris
avant la première mise à jour. Aucune convergence déclarée sur la seule variation
du coût. L'arrêt max_iterations signifie **non convergé**, tout en laissant un
état fini utilisable. Un seuil de protection configurable détecte un coût dépassant
divergence_factor × max(1, coût initial). Ce garde-fou n'est pas une preuve générale
de stabilité. Overflow, NaN/Infinity et gradients non finis lèvent FloatingPointError.
Aucun remplacement silencieux, clipping ou arrondi n'est effectué.

## Convexité, standardisation et conditionnement

En posant $Z=[X,\mathbf1]$ et $\theta=[w,b]$, la Hessienne vaut
$H=(2/m)Z^TZ$. Pour tout v, $v^THv=(2/m)\Vert Zv\Vert^2\geq0$ : J est convexe.
Si Z a rang complet, H est définie positive et le minimum est unique. Des
valeurs propres positives mais très inégales produisent pourtant une vallée
étroite : **rang complet ne signifie pas bon conditionnement**. Standardiser
les numériques peut améliorer les échelles sans supprimer toutes les redondances
ni les difficultés dues aux indicateurs rares. Dans le cas quadratique, une borne
classique est $0<\alpha<2/\lambda_{max}(H)$ ; aucune borne n'est calculée sur BikeShare ici.

One-Hot et interactions modifient les fonctions d'entrée $\phi_j(x)$, mais
$\hat y=b+\sum_j w_j\phi_j(x)$ reste **linéaire en coefficients**. Une interaction
entre deux features peut rendre la fonction non affine des variables sources.
Les préprocesseurs validés fournissent ces fonctions ; cette classe ne les réajuste pas.

## API et sémantique des diagnostics

`LinearRegressionScratch(learning_rate=.01, max_iterations=10000, tolerance=1e-8,
divergence_factor=1e12, record_parameter_history=False)`.

- fit(X,y,feature_names=None) : remet tout à zéro et ajuste w/b uniquement.
- predict(X) : exige un fit réussi et n colonnes ; produit un vecteur (m,).
- compute_loss / compute_gradients : état ajusté par défaut ; paramètres
  explicites `weights=..., bias=...` possibles avant fit pour l'étude mathématique.
- get_params() : hyperparamètres ; coef_ et intercept_ : paramètres appris.
- save(path), load(path) : JSON versionné avec SHA-256 canonique, sans pickle.
  Les dimensions, finitude, historiques et statuts sont validés au chargement.
  L'empreinte détecte une altération accidentelle, pas une preuve d'authenticité.

loss_history_[0] et gradient_norm_history_[0] décrivent l'état initial à zéro ;
l'élément t décrit l'état **après t mises à jour acceptées**. Ainsi, longueur =
n_iter_+1 et le dernier coût correspond aux paramètres finaux. L'historique
optionnel des paramètres suit le même index. Il est désactivé par défaut pour
limiter la mémoire. Un fit divergent rejette la tentative, conserve les derniers
diagnostics finis et renseigne failed_iteration_, mais predict/save sont invalidés.
Un nouvel appel à fit efface aussi l'ancien modèle si ses entrées sont invalides.
Les données d'entrée ne sont pas modifiées. Les noms de features sont annotatifs ;
l'appelant conserve l'ordre défini par le preprocessing.

## Vérification indépendante et limites

Les tests utilisent seulement des données synthétiques : droite 3x+5, modèle
2x1−4x2+3x3+7, données bruitées identifiables et dimensions fictives 11/56.
Chaque dérivée, y compris le biais, est comparée à la différence centrée
$(J(\theta+\epsilon e_j)-J(\theta-\epsilon e_j))/(2\epsilon)$.
Avec epsilon=1e-6, le compromis arrondi/troncature est contrôlé par des tolérances
absolues 1e-6 et relatives 1e-5 sur plusieurs paramètres non nuls. Les coûts
et gradients ont aussi des tests exacts empêchant une erreur commune de facteur 2.
`np.linalg.lstsq` n'est utilisé que dans les tests comme référence indépendante.

La norme absolue du gradient dépend des unités ; la tolérance reste à choisir
dans une future expérience autorisée. En rang déficient, les coefficients peuvent
ne pas être uniques ; aucune condition de convergence universelle n'est promise.
Les performances synthétiques ne démontrent aucune performance sur les locations.
Aucun modèle BikeShare, hyperparamètre BikeShare ou résultat de test réel n'est calculé.
