# Conventions et ambiguïtés — étape 1.3

Consultation : 16 décembre 2026, Africa/Casablanca. CONFIRMED = définition suffisamment établie ; EMPIRICALLY_SUPPORTED = soutien empirique sans confirmation documentaire complète ; UNRESOLVED = contradiction ou information non confirmée.

| Convention | Statut | Preuves / définition | Stratégie prudente |
| --- | --- | --- | --- |
| Années | CONFIRMED | 0=2011 ; 1=2012, confirmé dans les descriptions et toutes les dates. | Ne pas extrapoler automatiquement ce code à une troisième année. |
| Mois | CONFIRMED | 1=janvier à 12=décembre ; correspondance vérifiée avec chaque date. | Conserver le caractère cyclique, sans encodage maintenant. |
| Jours de semaine | EMPIRICALLY_SUPPORTED | 0=dimanche à 6=samedi : vérifié dans les deux CSV ; le codage numérique n’est pas détaillé dans R/U. | Documenter la provenance empirique. |
| Heures | CONFIRMED | 0 à 23 dans hour.csv ; pas de hr dans day.csv. | Codes cycliques, sans fuseau garanti. |
| Jours fériés | CONFIRMED | 0/1 dans le contexte historique de Washington D.C., référence DCHR dans R. | Ne pas remplacer par un calendrier marocain ; archive DCHR indépendante non revalidée. |
| Jours ouvrables | CONFIRMED | 1 si weekday hors {0,6} et holiday=0 ; 100 % de conformité dans les deux CSV. | Évaluer la redondance seulement plus tard. |
| Saisons | EMPIRICALLY_SUPPORTED | Transitions et libellés UCI plus cohérents avec les dates ; R reste contradictoire. | Afficher Season 1–4 ; ne pas masquer la contradiction ni modifier les codes. |
| Catégories météo | CONFIRMED | Codes 1 à 4 définis dans R/U ; garder neige et orage dans la catégorie 3. | Libellés simplifiés avec détails ; catégorie 4 conservée malgré sa rareté. |
| Températures | UNRESOLVED | Formules R et U différentes ; U précise une portée horaire, pas un inverse journalier confirmé. | Garder les valeurs normalisées ; aucun convertisseur Celsius. |
| Humidité | CONFIRMED | Division par 100 dans R/U ; pourcentage = 100 × hum sur l’échelle documentée. | Aucune conversion mise en œuvre ni protocole instrumental inventé. |
| Vent | UNRESOLVED | Division par 67 confirmée ; unité physique originale inconnue (null). | Ne pas afficher km/h, m/s ou mph sans preuve ; conserver l’échelle normalisée. |
| Fuseau / DST | UNRESOLVED | Aucun décalage ou fuseau fourni par ligne. | Garder les timestamps naïfs ; ne pas corriger les changements d’heure par hypothèse. |
| Heures absentes | EMPIRICALLY_SUPPORTED | 165 créneaux absents de la grille naïve ; 0 cellule manquante dans les lignes présentes. | Proposer de conserver les lignes existantes sans ajout artificiel, sauf justification future ; non implémenté. |

Les statuts portent sur chaque convention, pas sur une qualité globale irréprochable. Les coefficients du vent peuvent être confirmés alors que son unité reste inconnue. Les unités inconnues restent null dans le JSON. Les libellés proposés sont des conventions de présentation, pas de nouvelles données.

Voir [le dictionnaire détaillé](data_dictionary.md) pour les définitions, les deux correspondances saisonnières, les dix périodes observées et les formules thermiques contradictoires. [Le JSON](data_dictionary.json) contient les 17 fiches, les diagnostics et les sources avec dates et limites d’accès.

Aucun choix définitif de features, transformation, calendrier remplacé, séparation, EDA ou modèle. L’étape 1.4 attend une validation explicite.
