# Publication GitHub — BikeShare Demand AI

## A. Statut

**READY avant commit/push.** Cette version du rapport documente les contrôles
préparatoires ; le résultat réel sera enregistré après publication.

## B–F. Destination et contenu

- Dépôt : https://github.com/Yassine-Al/BikeShare
- Branche : `main`. Dépôt distant initialement vide, vérifié avec ls-remote et fetch.
- Commit, nombre de fichiers et taille : à compléter après publication réelle.
- Codes, données UCI/attribution, matrices, modèles/préprocesseurs, six notebooks,
  figures, documentation, tests, quatre clips et compilation sont sélectionnés.

## G. Exclusions

`.venv`, caches, secrets/.env, configurations IDE, logs et rendus intermédiaires,
archives redondantes et captures brutes de diagnostic sont exclus sans suppression
locale. Six captures desktop propres sont incluses dans les ressources et rapports.
L'archive officielle UCI est conservée, car le validateur en vérifie l'empreinte.
Les cinq MP4 définitifs sont explicitement autorisés. Aucun fichier sélectionné
n'atteint 50 MiB ; GitHub bloque les fichiers dépassant 100 MiB
([documentation officielle](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)).

## H. Tests exécutés avant publication

```text
258 passed in 37.34s
No broken requirements found.
```

Validateur dataset : PASS, quatre avertissements connus documentés. Audit scientifique
en lecture seule : PASS, chargement des modèles/préprocesseurs et prédictions de
référence cohérents. Sorties complètes : [rapport JSON](github_publication.json).

## I. README

README principalement anglais : icône, badges technologiques exacts, captures
authentiques, huit pages, pipeline/architecture, équations, comparaison V1/V2,
résultats provenant des JSON, installation, notebooks, rendu Manim et tests,
limites, perspectives, auteur disponible et attribution UCI. Pas de badge CI,
déploiement fictif ou licence logicielle ajoutée.

## J. Intégrité scientifique

Données, matrices, modèles, préprocesseurs, code mathématique, résultats numériques
et cinq vidéos inchangés ; aucune dépendance modifiée et aucun entraînement.
Les attributs Git préservent les octets malgré core.autocrlf. Les anciens rapports
d'environnement sont anonymisés uniquement pour leurs chemins de poste : leurs
empreintes historiques décrivent l'état au moment de chaque validation.

## K. Difficultés et limites

L'accès réseau et les écritures Git nécessitent le contexte approuvé. L'exception
safe.directory vise exactement ce projet et reste limitée au processus : aucune
configuration globale modifiée. Un helper temporaire nommé inspect.py masquait
le module standard : renommé avant les tests. Le traitement d'un rapport JSON
sous forme de liste a aussi été corrigé ; schéma et résultats conservés.

Les scans n'ont trouvé aucun secret ; l'adresse de contact de l'auteur UCI est
une attribution publique, et X@np.array est un faux positif syntaxique.
Les scans restent heuristiques. GitHub CLI est absent : description/topics non
modifiés, visibilité conservée. L'audit académique demeure PARTIAL pour ses
limites visuelles connues, indépendamment de la publication Git.

## L. Commandes Git

Inventaire des commandes réellement exécutées dans le JSON. Aucun push forcé,
reset destructif, effacement de branche ou réécriture d'historique.
