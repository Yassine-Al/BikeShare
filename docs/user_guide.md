# Guide de démonstration et préparation de la livraison

Depuis la racine, sans activation de micromamba :

```powershell
.\.venv\Scripts\python.exe -m streamlit run application/app.py --server.address=127.0.0.1
```

Ouvrir l'URL locale affichée. Arrêter avec Ctrl+C. Aucun compte ou service cloud requis.

## Les huit pages

| Page | Utilisation et précautions |
|---|---|
| Overview | Vue du projet, séparation et métriques archivées ; choisir la politique brute/non négative |
| Data Explorer | Filtrer train, Reset all filters, choisir colonnes/pages, rechercher le dictionnaire et télécharger le CSV |
| Data Analytics | Choisir Demand patterns / Time analysis / Weather analysis / Feature relationships ; train uniquement |
| Demand Prediction | Preset facultatif, sept conditions en sections, Predict Demand ; toute modification retire le résultat |
| Scenario Comparison | Choisir/modifier A/B, copier, inverser ou changer une variable ; Compare Scenarios puis CSV |
| 24h Forecast | Simple : météo constante ; Advanced : météo éditable par heure ; Generate 24h Forecast puis CSV |
| Model Performance | Comparer rapports train/validation/test et sorties ; séries résiduelles détaillées pour test archivé |
| How It Works | Pipeline interactif, formules, simulateur synthétique et quatre vidéos Manim locales sans autoplay |

Humidité des curseurs en pourcentage, divisée par 100 ; `hum` dans les tableaux et
CSV est une fraction [0,1]. Température et vent sont normalisés, sans unité physique
supposée. Les catégories météo 1–4 et saisons 1–4 sont des codes. La météo 4 n'a
que trois exemples train : l'avertissement doit rester visible.

Les estimations continues non négatives sont `max(0, raw)`. L'entier d'affichage
utilise floor(value+0.5). Écarts, métriques et totaux journaliers utilisent les
valeurs continues avant arrondi. Référence A=0 : variation relative non définie.
Une ligne horaire invalide bloque tout total journalier. Égalité de maximum/minimum :
première heure retenue. Les journées sont conditionnelles, sans météo réelle ni garantie.

## Validation visuelle

Preuves réutilisées de la refonte du 16 décembre 2026, après autorisation explicite
de la fenêtre Chrome BikeShare. Les huit pages ont été ouvertes sur desktop ;
leurs premiers écrans ont aussi été inspectés à 390×844. Le menu mobile s’ouvre
et se ferme après navigation. How It Works a été affiché à 768×1024, 1366×768
et 1920×1080 dans l’émulateur Chrome. Ce sont des viewports, pas des appareils physiques.

Les captures réelles et leur sélection se trouvent dans reports/screenshots/ et
[presentation/assets_index.md](../presentation/assets_index.md). Aucun BEFORE
n’a pu être capturé : accès initial indisponible. Les preuves natives de certains
viewports montrent DevTools autour de l’application. Une notification IDM masque
une partie de la capture mobile Scenario Comparison ; ne pas l’utiliser en soutenance.

Les parcours AppTest couvrent toutes les actions importantes : reset, presets,
copie/inversion, une variable, invalidation des résultats, éditeur invalide et CSV.
Dans Chrome, une prédiction, Rainy/Sunny, les modes Simple/Advanced, les téléchargements
CSV et le démarrage du lecteur Manim ont été observés. Les fichiers CSV téléchargés
ont été relus : deux scénarios et 24 heures, valeurs continues cohérentes.

**Reste à compléter, sans déclarer ces points validés :**

- [ ] Parcours exhaustifs sur chaque combinaison page/taille et contrôle complet du focus clavier.
- [ ] Capture définitive de Demand Prediction après compactage des champs ; remplacer les captures intermédiaires signalées.
- [ ] Captures mobiles propres, sans DevTools ni notification tierce, pour la soutenance.
- [ ] Isoler les messages de canal asynchrone observés dans la console du profil Chrome avec extensions.
- [ ] Revenir si nécessaire à une vue normale avec F12 (fermer DevTools), puis F11 (quitter le plein écran), et ouvrir Overview.

La vérification a été arrêtée par Échap utilisateur ; aucun contrôle UI supplémentaire
n’est déclaré effectué après cette interruption. Aucune extension, préférence de
sécurité ou configuration IDM n’a été modifiée. Il ne faut pas confondre les messages
console avec une erreur Python applicative : AppTest et les journaux serveur n’en montrent pas.

## Livraison académique future — aucune archive créée ici

| À inclure | Rôle |
|---|---|
| src/, scripts/, config/, tests/ | Code principal, validations et contrats |
| data/raw/ | Sources officielles, métadonnées, attribution et licence CC BY 4.0 |
| data/processed/ | Matrices/contextes/cibles et manifeste de préparation |
| models/preprocessors/, models/trained/ | États JSON et sélection verrouillée |
| notebooks/ | Principal exécuté et cinq intermédiaires conservés |
| application/, .streamlit/ | Démonstration locale et thème |
| manim/scenes/, manim/common.py, manim.cfg | Sources des animations |
| video/animations/*.mp4 | Quatre clips et compilation ; inclus explicitement dans Git pour la reproduction |
| reports/, docs/, README, AGENTS, requirements* | Résultats, figures, preuves et procédures |
| presentation/manim_narration.md | Narration bilingue ; autres supports après leur phase |

À exclure de la future archive : `.venv`, `.git`, caches, temporaires,
`manim/media`, segments de rendu intermédiaires, `.env`, secrets et fichiers
personnels. Relire les chemins de poste dans les anciens rapports d'environnement
avant diffusion : ils décrivent cette machine et ne sont pas des instructions portables.
Ne supprimer aucun fichier utilisateur ; préparer une sélection pour la phase 14.
Ne pas inventer de licence générale du code si le groupe n'en a pas décidé.

## Groupe et future vidéo de dix minutes

| Membre | Nom/prénom | Filière/établissement | Créneau proposé | Sujet |
|---|---|---|---|---|
| Étudiant 1 | À compléter | À compléter | 00:00–02:30 | Problème, dataset, qualité, EDA et clip régression |
| Étudiant 2 | À compléter | À compléter | 02:30–05:00 | Préparation, MSE, gradients ; clips MSE/descente |
| Étudiant 3 | À compléter | À compléter | 05:00–07:30 | V1/V2, sélection, test, sklearn et clip convergence |
| Étudiant 4 | À compléter | À compléter | 07:30–10:00 | Démonstration Streamlit, limites et conclusion |

Chaque étudiant dispose de 150 secondes, animations et transitions comprises.
Les 110 secondes Manim s'insèrent dans ces créneaux, elles ne s'ajoutent pas aux
dix minutes. C'est une proposition de répartition à confirmer par le groupe,
pas une présentation ou un montage définitif. Répéter ensuite les transitions,
vérifier les noms et enregistrer les voix réelles lors de la phase prévue.
