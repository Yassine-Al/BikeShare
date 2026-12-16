# Narration — animations mathématiques BikeShare

Quatre vidéos silencieuses, 110 secondes au total. Texte anglais à prononcer
calmement, avec des pauses entre les phrases. Aucune voix générée. Les formules
sont expliquées oralement sans dicter chaque indice. Les temps sont relatifs à
chaque vidéo ; les plages globales concernent uniquement la compilation facultative.

## 01 — Linear regression · 00:00–00:20

| Temps local | English narration | Traduction française |
| --- | --- | --- |
| 0–4 s | These points are synthetic. | Ces points sont synthétiques. |
| 4–8.5 s | The slope w controls the rise. The bias b sets the starting height. | La pente w contrôle la montée. Le biais b fixe la hauteur initiale. |
| 8.5–13 s | We predict y hat as w x plus b. | On prédit y chapeau par w fois x plus b. |
| 13–17 s | BikeShare combines encoded inputs in the same linear form. | BikeShare combine les entrées encodées avec cette même forme linéaire. |
| 17–20 s | Now, how do we measure error? | Maintenant, comment mesurer l'erreur ? |

Formules : dire « y hat » pour la prédiction ; la formulation matricielle
regroupe les observations. b est ajouté à toutes les lignes, d'où b fois le
vecteur de uns affiché à l'écran.

## 02 — Mean squared error · 00:20–00:45 global

| Temps local | English narration | Traduction française |
| --- | --- | --- |
| 0–5.5 s | Each orange segment is a prediction error: y hat minus y. | Chaque segment orange est une erreur de prédiction : y chapeau moins y. |
| 5.5–10.5 s | Square each error, then take the mean. | On élève chaque erreur au carré, puis on prend la moyenne. |
| 10.5–13 s | This is MSE, with no factor one half. | C'est la MSE, sans facteur un demi. |
| 13–18 s | Watch the cost change as the line moves. Large errors receive a larger penalty. | Le coût change lorsque la droite bouge. Les grandes erreurs sont davantage pénalisées. |
| 18–25 s | Next, we use gradients to reduce this cost. | Ensuite, on utilise les gradients pour réduire ce coût. |

Prononcer MSE « em ess ee ». Le coût va de 1.4167 à 0.6875 : valeurs arrondies
pour l'affichage, calculées sur les trois observations synthétiques visibles.
Les carrés ont des côtés proportionnels à la longueur absolue des erreurs.

## 03 — Gradient descent · 00:45–01:20 global

| Temps local | English narration | Traduction française |
| --- | --- | --- |
| 0–2.5 s | First, compute the errors. | D'abord, on calcule les erreurs. |
| 2.5–5.5 s | Both gradients include two over m. | Les deux gradients incluent deux sur m. |
| 5.5–10 s | Use X transpose for the weights, and sum the errors for the bias. | On utilise X transposé pour les poids, et la somme des erreurs pour le biais. |
| 10–13 s | Subtract alpha times each gradient. | On soustrait alpha fois chaque gradient. |
| 13–20.2 s | Here, a smaller step moves toward the minimum. | Ici, un pas plus petit fait avancer vers le minimum. |
| 20.2–23.2 s | Our NumPy model follows the same principle. | Notre modèle NumPy suit le même principe. |
| 23.2–28 s | Too large a step makes the cost grow. | Un pas trop grand fait croître le coût. |
| 28–35 s | Finally, let us see the saved BikeShare training curves. | Enfin, regardons les courbes d'entraînement BikeShare sauvegardées. |

Prononcer alpha « al-fa », X transpose « ex trans-pose ». Les deux gradients
utilisent le même état avant une mise à jour simultanée. La parabole représente
uniquement J_s(theta)=theta², une simplification à un paramètre ; ce n'est pas
la véritable surface de coût à 57 paramètres. Le point suit les mises à jour
calculées : alpha=0.25, puis alpha=1.1 pour illustrer deux pas divergents.

## 04 — Model convergence · 01:20–01:50 global

| Temps local | English narration | Traduction française |
| --- | --- | --- |
| 0–3 s | These are saved training costs. | Ce sont des coûts d'entraînement sauvegardés. |
| 3–9 s | Both models start at the same cost. V2 reaches a lower training MSE. | Les deux modèles commencent au même coût. V2 atteint une MSE train plus faible. |
| 9–13 s | The cards show the actual update counts. | Les cartes montrent les vrais nombres de mises à jour. |
| 13–18.5 s | Validation selected V2 before the final test. | La validation a sélectionné V2 avant le test final. |
| 18.5–23 s | These test results stay separate from model selection. | Ces résultats test restent séparés de la sélection du modèle. |
| 23–27 s | Richer inputs, still linear in the coefficients. | Des entrées plus expressives, toujours linéaire en coefficients. |
| 27–30 s | R squared is not prediction accuracy. | R carré n'est pas un pourcentage de prédictions correctes. |

Les courbes relient des échantillons exacts des historiques ; l'axe des
itérations utilise explicitement log10(t+1). Aucun lissage ni réentraînement.
Les cartes présentent les erreurs test brutes et après max(0, raw), sans arrondi
préalable des prédictions. Cette dernière scène clôt les animations.
