# Règles permanentes — BikeShare Demand AI

Ces règles s'appliquent à tous les agents Codex intervenant dans ce projet
académique. Le travail se fait à la racine du dossier courant et suit les étapes
explicitement demandées par l'utilisateur.

1. Travailler uniquement sur l'étape demandée.
2. Ne jamais anticiper les phases suivantes sans autorisation.
3. Respecter l'architecture existante.
4. Inspecter les fichiers existants avant toute modification ; ne rien supprimer
   ou écraser sans justification.
5. Privilégier un code pédagogique, lisible, maintenable et testable.
6. Utiliser des noms de variables et de fonctions explicites.
7. Utiliser des commentaires et des explications en français.
8. Conserver les noms des variables originales du dataset lorsque cela facilite
   leur compréhension.
9. Ne jamais utiliser de modèle de régression préexistant comme modèle principal.
   Implémenter une régression linéaire multiple avec NumPy et une descente de
   gradient. Scikit-learn est autorisé uniquement pour le prétraitement, les
   métriques et la comparaison des performances.
10. Implémenter manuellement les calculs mathématiques fondamentaux, notamment
    les prédictions, la fonction de coût, les gradients et les mises à jour.
11. Éviter les fuites de données.
12. Exclure les variables casual et registered des entrées du modèle, car leur
    somme correspond à la cible cnt.
13. Utiliser une séparation chronologique des données.
14. Ajuster les transformations de prétraitement uniquement sur les données
    d'entraînement.
15. Garantir la reproductibilité des expériences : documenter les données,
    paramètres, versions validées et graines aléatoires lorsqu'elles s'appliquent.
16. Ne jamais inventer des données, métriques ou résultats expérimentaux.
17. Utiliser le même prétraitement pour l'entraînement et les prédictions dans
    l'application.
18. Ne pas utiliser de dépendances inutiles ; ajouter et vérifier les dépendances
    uniquement lors de la phase concernée.
19. Tester chaque fonctionnalité avant de déclarer qu'elle fonctionne ; signaler
    explicitement les vérifications non exécutées ou échouées.
20. Fournir un rapport de validation à la fin de chaque étape, avec les commandes
    exécutées, les résultats observés et les éventuels blocages.
21. Ne pas passer automatiquement à l'étape suivante ; s'arrêter après le rapport
    et attendre une nouvelle instruction de l'utilisateur.

## Périmètre — publication GitHub

Publier le projet dans https://github.com/Yassine-Al/BikeShare.git selon la demande
explicite de l'utilisateur : configuration locale d'origin, fetch, contrôle de
l'historique, sélection des fichiers, commit professionnel et push sans force.
Préserver les 21 règles permanentes et l'historique distant. Autoriser README
principal en anglais, exclusions des fichiers personnels/caches/intermédiaires,
inclusion des cinq vidéos définitives, anonymisation des chemins de poste dans
les anciens documents et rapports d'environnement, et rapport de publication.
Préserver les octets des données, matrices, modèles, préprocesseurs, sources
scientifiques, métriques et vidéos. Aucun entraînement ni nouvelle campagne,
installation de dépendance, changement global Windows ou Conda/micromamba.
Exécuter les tests et validateurs existants, contrôler les fichiers indexés et
les secrets avant commit, puis vérifier le commit réellement publié et Git status.
Ne pas ajouter de licence logicielle, changer la visibilité, réécrire l'historique
ou utiliser push --force/reset --hard. S'arrêter après le rapport de publication.
