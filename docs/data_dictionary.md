# Dictionnaire des données — BikeShare Demand AI

## 1. Introduction

Dictionnaire des 17 variables de hour.csv, étape 1.3. Aucun encodage, normalisation, entraînement ou choix définitif des autres features. Les traductions et propositions d’affichage sont rédigées pour le projet.

## 2. Origine du dataset

UCI Bike Sharing 275, Hadi Fanaee-T et João Gama (article associé). Capital Bikeshare, Washington D.C., 2011–2012 ; licence CC BY 4.0 selon UCI. hour.csv est horaire ; day.csv conserve des agrégats journaliers, sans hr. Les unités de compte deviennent des locations par jour dans day.csv.

## 3. Organisation des variables

Identification : instant. Calendrier : dteday, season, yr, mnth, hr, holiday, weekday, workingday. Météo : weathersit, temp, atemp, hum, windspeed. Composantes : casual, registered. Cible : cnt.
DOCUMENTED = définition de source ; OBSERVED = mesure du CSV ; DEDUCED = interprétation ; HYPOTHESIS = scénario non prouvé ; PROJECT_CONVENTION = proposition du projet. Ces niveaux sont conservés dans chaque fiche JSON.

## 4. Tableau général des 17 variables

| Nom | Français | English | Catégorie | Stockage | Nature sémantique | Min–max observé | Distinctes | Statut |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| instant | Identifiant de l’observation | Record identifier | identification | int64 | identifier | 1 → 17379 | 17379 | CONFIRMED |
| dteday | Date de l’observation | Observation date | calendar | str | date | 2011-01-01 → 2012-12-31 | 731 | CONFIRMED |
| season | Code de saison | Season code | calendar | int64 | nominal_category | 1 → 4 | 4 | EMPIRICALLY_SUPPORTED |
| yr | Code de l’année | Year code | calendar | int64 | binary_category | 0 → 1 | 2 | CONFIRMED |
| mnth | Mois de l’année | Month of year | calendar | int64 | cyclic_category | 1 → 12 | 12 | CONFIRMED |
| hr | Heure de la journée | Hour of day | calendar | int64 | cyclic_category | 0 → 23 | 24 | CONFIRMED |
| holiday | Indicateur de jour férié | Holiday indicator | calendar | int64 | binary_category | 0 → 1 | 2 | CONFIRMED |
| weekday | Jour de la semaine | Day of week | calendar | int64 | cyclic_category | 0 → 6 | 7 | EMPIRICALLY_SUPPORTED |
| workingday | Indicateur de jour ouvrable | Working-day indicator | calendar | int64 | binary_category | 0 → 1 | 2 | CONFIRMED |
| weathersit | Situation météorologique | Weather situation | weather | int64 | ordinal_weather_category | 1 → 4 | 4 | CONFIRMED |
| temp | Température normalisée | Normalized air temperature | weather | float64 | continuous_normalized | 0.02 → 1.0 | 50 | UNRESOLVED |
| atemp | Température ressentie normalisée | Normalized apparent temperature | weather | float64 | continuous_normalized | 0.0 → 1.0 | 65 | UNRESOLVED |
| hum | Humidité normalisée | Normalized humidity | weather | float64 | continuous_normalized | 0.0 → 1.0 | 89 | CONFIRMED |
| windspeed | Vitesse du vent normalisée | Normalized wind speed | weather | float64 | continuous_normalized | 0.0 → 0.8507 | 30 | UNRESOLVED |
| casual | Locations des usagers occasionnels | Casual-user rental count | count_component | int64 | discrete_count | 0 → 367 | 322 | CONFIRMED |
| registered | Locations des usagers enregistrés | Registered-user rental count | count_component | int64 | discrete_count | 0 → 886 | 776 | CONFIRMED |
| cnt | Nombre total de locations | Total rental count | target | int64 | discrete_count | 1 → 977 | 869 | CONFIRMED |

## 5. Fiches détaillées

### instant — Identifiant de l’observation

| Champ | Contenu |
| --- | --- |
| Nom original | instant |
| Nom français | Identifiant de l’observation |
| Nom anglais | Record identifier |
| Description française | Index de ligne fourni par les auteurs, lié à l’ordre des observations ; ce n’est ni une quantité de demande ni une heure complète. |
| Description anglaise | Source record index; it is neither a demand measurement nor a full timestamp. |
| Catégorie fonctionnelle | identification |
| Type informatique observé | int64 |
| Nature statistique et sémantique | identifier |
| Domaine documenté | entier identifiant ; unicité observée, pas une garantie universelle |
| Domaine observé (horaire) | {"minimum": 1, "maximum": 17379, "values": null} |
| Valeurs distinctes | 17379 |
| Unités originale et dans le dataset | {"original": null, "dataset": "index sans unité"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 1} |
| Disponibilité potentielle (hypothèse de scénario) | Index du fichier historique ; pas d’identifiant futur canonique garanti. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Index lié à l’ordre historique, pouvant encoder un effet de temps artificiel."} |
| Relations sémantiques, sans causalité prouvée | ["dteday", "hr"] |
| Traitements envisageables, non exécutés | Discuter ultérieurement le rôle d’un identifiant ordonné ; ne pas le confondre avec un signal causal ou une feature déjà retenue. |
| Précautions | Discuter ultérieurement le rôle d’un identifiant ordonné ; ne pas le confondre avec un signal causal ou une feature déjà retenue. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Index du fichier historique ; pas d’identifiant futur canonique garanti.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Discuter ultérieurement le rôle d’un identifiant ordonné ; ne pas le confondre avec un signal causal ou une feature déjà retenue.", "sources": []}] |

### dteday — Date de l’observation

| Champ | Contenu |
| --- | --- |
| Nom original | dteday |
| Nom français | Date de l’observation |
| Nom anglais | Observation date |
| Description française | Date civile associée au compte ; dans hour.csv elle doit être combinée à hr pour repérer une heure. |
| Description anglaise | Calendar date of the observation; hour.csv also requires hr to locate an hourly record. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | str |
| Nature statistique et sémantique | date |
| Domaine documenté | date au format YYYY-MM-DD |
| Domaine observé (horaire) | {"minimum": "2011-01-01", "maximum": "2012-12-31", "values": null} |
| Valeurs distinctes | 731 |
| Unités originale et dans le dataset | {"original": null, "dataset": "date civile"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": "2011-01-01"} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["yr", "mnth", "weekday", "hr"] |
| Traitements envisageables, non exécutés | Extractions calendaires ou représentation temporelle envisageables plus tard ; aucun calcul de feature d’entraînement ici. |
| Précautions | Extractions calendaires ou représentation temporelle envisageables plus tard ; aucun calcul de feature d’entraînement ici. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Extractions calendaires ou représentation temporelle envisageables plus tard ; aucun calcul de feature d’entraînement ici.", "sources": []}] |

### season — Code de saison

| Champ | Contenu |
| --- | --- |
| Nom original | season |
| Nom français | Code de saison |
| Nom anglais | Season code |
| Description française | Catégorie saisonnière ; les codes sont documentés mais les noms des saisons se contredisent entre Readme et UCI. |
| Description anglaise | Season category with conflicting season labels in the Readme and UCI page. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | nominal_category |
| Domaine documenté | codes entiers 1,2,3,4 ; signification discutée dans les conventions |
| Domaine observé (horaire) | {"minimum": 1, "maximum": 4, "values": [1, 2, 3, 4]} |
| Valeurs distinctes | 4 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code catégoriel"} |
| Codes | {"1": {"neutral_label": "Season 1", "empirically_supported_label_fr": "hiver"}, "2": {"neutral_label": "Season 2", "empirically_supported_label_fr": "printemps"}, "3": {"neutral_label": "Season 3", "empirically_supported_label_fr": "été"}, "4": {"neutral_label": "Season 4", "empirically_supported_label_fr": "automne"}} |
| Exemple réel identifié par instant | {"instant": 1, "value": 1} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday", "mnth"] |
| Traitements envisageables, non exécutés | Conserver les codes et proposer Season 1 à Season 4 comme libellés neutres ; libellés saisonniers UCI accompagnés du statut empirique seulement. |
| Précautions | Conserver les codes et proposer Season 1 à Season 4 comme libellés neutres ; libellés saisonniers UCI accompagnés du statut empirique seulement. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | EMPIRICALLY_SUPPORTED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Conserver les codes et proposer Season 1 à Season 4 comme libellés neutres ; libellés saisonniers UCI accompagnés du statut empirique seulement.", "sources": []}] |

### yr — Code de l’année

| Champ | Contenu |
| --- | --- |
| Nom original | yr |
| Nom français | Code de l’année |
| Nom anglais | Year code |
| Description française | Indicateur de l’année historique : 0 pour 2011 et 1 pour 2012, pas une année civile complète. |
| Description anglaise | Historical year indicator: 0 for 2011 and 1 for 2012, rather than a full year number. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | binary_category |
| Domaine documenté | 0=2011 ; 1=2012 |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 1, "values": [0, 1]} |
| Valeurs distinctes | 2 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code binaire"} |
| Codes | {"0": "2011", "1": "2012"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 0} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday"] |
| Traitements envisageables, non exécutés | Une année future ne se ramène pas automatiquement à 0/1 ; définir ultérieurement la portée temporelle du modèle. |
| Précautions | Une année future ne se ramène pas automatiquement à 0/1 ; définir ultérieurement la portée temporelle du modèle. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Une année future ne se ramène pas automatiquement à 0/1 ; définir ultérieurement la portée temporelle du modèle.", "sources": []}] |

### mnth — Mois de l’année

| Champ | Contenu |
| --- | --- |
| Nom original | mnth |
| Nom français | Mois de l’année |
| Nom anglais | Month of year |
| Description française | Numéro du mois civil, cyclique : décembre et janvier sont voisins dans le cycle annuel. |
| Description anglaise | Calendar month number; December and January are adjacent in the annual cycle. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | cyclic_category |
| Domaine documenté | entier 1 à 12 |
| Domaine observé (horaire) | {"minimum": 1, "maximum": 12, "values": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]} |
| Valeurs distinctes | 12 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code de mois"} |
| Codes | {"1": "janvier", "2": "février", "3": "mars", "4": "avril", "5": "mai", "6": "juin", "7": "juillet", "8": "août", "9": "septembre", "10": "octobre", "11": "novembre", "12": "décembre"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 1} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday", "season"] |
| Traitements envisageables, non exécutés | Discuter encodage cyclique ou catégoriel ultérieurement ; aucun encodage appliqué. |
| Précautions | Discuter encodage cyclique ou catégoriel ultérieurement ; aucun encodage appliqué. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. Variable cyclique : la frontière du cycle doit être respectée. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Discuter encodage cyclique ou catégoriel ultérieurement ; aucun encodage appliqué.", "sources": []}] |

### hr — Heure de la journée

| Champ | Contenu |
| --- | --- |
| Nom original | hr |
| Nom français | Heure de la journée |
| Nom anglais | Hour of day |
| Description française | Heure civile de 0 à 23 ; 23 et 0 sont voisins dans le cycle quotidien ; aucun décalage UTC n’est fourni. |
| Description anglaise | Hour from 0 to 23, cyclic across midnight, with no supplied UTC offset. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | cyclic_category |
| Domaine documenté | entier 0 à 23 |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 23, "values": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23]} |
| Valeurs distinctes | 24 |
| Unités originale et dans le dataset | {"original": null, "dataset": "heure codée, pas une durée"} |
| Codes | {"0": "00:00 (code horaire)", "1": "01:00 (code horaire)", "2": "02:00 (code horaire)", "3": "03:00 (code horaire)", "4": "04:00 (code horaire)", "5": "05:00 (code horaire)", "6": "06:00 (code horaire)", "7": "07:00 (code horaire)", "8": "08:00 (code horaire)", "9": "09:00 (code horaire)", "10": "10:00 (code horaire)", "11": "11:00 (code horaire)", "12": "12:00 (code horaire)", "13": "13:00 (code horaire)", "14": "14:00 (code horaire)", "15": "15:00 (code horaire)", "16": "16:00 (code horaire)", "17": "17:00 (code horaire)", "18": "18:00 (code horaire)", "19": "19:00 (code horaire)", "20": "20:00 (code horaire)", "21": "21:00 (code horaire)", "22": "22:00 (code horaire)", "23": "23:00 (code horaire)"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 0} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday"] |
| Traitements envisageables, non exécutés | Discuter encodage cyclique/catégoriel ; aucune transformation appliquée, attention à la convention horaire. |
| Précautions | Discuter encodage cyclique/catégoriel ; aucune transformation appliquée, attention à la convention horaire. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. Variable cyclique : la frontière du cycle doit être respectée. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Discuter encodage cyclique/catégoriel ; aucune transformation appliquée, attention à la convention horaire.", "sources": []}] |

### holiday — Indicateur de jour férié

| Champ | Contenu |
| --- | --- |
| Nom original | holiday |
| Nom français | Indicateur de jour férié |
| Nom anglais | Holiday indicator |
| Description française | Indicateur de jour férié du contexte historique de Washington D.C., référencé au calendrier DCHR par les auteurs. |
| Description anglaise | Holiday indicator for the historical Washington D.C. calendar referenced by the authors. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | binary_category |
| Domaine documenté | 0=non férié ; 1=férié |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 1, "values": [0, 1]} |
| Valeurs distinctes | 2 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code binaire"} |
| Codes | {"0": "non férié", "1": "férié (Washington D.C.)"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 0} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday", "weekday", "workingday"] |
| Traitements envisageables, non exécutés | Employer ultérieurement un calendrier historique approprié ; ne pas substituer le calendrier marocain. |
| Précautions | Employer ultérieurement un calendrier historique approprié ; ne pas substituer le calendrier marocain. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Employer ultérieurement un calendrier historique approprié ; ne pas substituer le calendrier marocain.", "sources": []}] |

### weekday — Jour de la semaine

| Champ | Contenu |
| --- | --- |
| Nom original | weekday |
| Nom français | Jour de la semaine |
| Nom anglais | Day of week |
| Description française | Code du jour ; la correspondance 0=dimanche à 6=samedi est vérifiée sur les dates, mais pas détaillée numériquement dans le Readme. |
| Description anglaise | Day-of-week code; Sunday=0 through Saturday=6 is confirmed empirically against the dates. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | cyclic_category |
| Domaine documenté | codes 0 à 6 ; encodage numérique vérifié empiriquement |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 6, "values": [0, 1, 2, 3, 4, 5, 6]} |
| Valeurs distinctes | 7 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code cyclique"} |
| Codes | {"0": "dimanche", "1": "lundi", "2": "mardi", "3": "mercredi", "4": "jeudi", "5": "vendredi", "6": "samedi"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 6} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["dteday", "workingday"] |
| Traitements envisageables, non exécutés | Encodage cyclique ou catégoriel à discuter ; les distances entre codes ne sont pas métriques. |
| Précautions | Encodage cyclique ou catégoriel à discuter ; les distances entre codes ne sont pas métriques. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. Variable cyclique : la frontière du cycle doit être respectée. |
| Statut documentaire | EMPIRICALLY_SUPPORTED |
| Sources consultées | ["R", "U", "H", "J", "Q"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "R/U définissent le jour de la semaine sans table numérique explicite 0–6 ; la correspondance numérique vient des dates.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Les 17 379 heures et 731 jours vérifient 0=dimanche à 6=samedi contre dteday.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Encodage cyclique ou catégoriel à discuter ; les distances entre codes ne sont pas métriques.", "sources": []}] |

### workingday — Indicateur de jour ouvrable

| Champ | Contenu |
| --- | --- |
| Nom original | workingday |
| Nom français | Indicateur de jour ouvrable |
| Nom anglais | Working-day indicator |
| Description française | Vaut 1 si la date n’est ni un samedi ou dimanche ni un jour férié, sinon 0. |
| Description anglaise | One when the date is neither a weekend nor a holiday, otherwise zero. |
| Catégorie fonctionnelle | calendar |
| Type informatique observé | int64 |
| Nature statistique et sémantique | binary_category |
| Domaine documenté | 0=non ouvrable ; 1=ouvrable |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 1, "values": [0, 1]} |
| Valeurs distinctes | 2 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code binaire"} |
| Codes | {"0": "non ouvrable", "1": "ouvrable"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 0} |
| Disponibilité potentielle (hypothèse de scénario) | Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur. |
| Risque de fuite | {"level": "LOW", "reason": "Information calendaire ex ante possible ; respecter l’horizon de prédiction et le protocole chronologique futur."} |
| Relations sémantiques, sans causalité prouvée | ["weekday", "holiday"] |
| Traitements envisageables, non exécutés | Évaluer plus tard la redondance avec weekday et holiday, sans choisir les features maintenant. |
| Précautions | Évaluer plus tard la redondance avec weekday et holiday, sans choisir les features maintenant. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Potentiellement disponible depuis la date/heure demandée et le calendrier historique pertinent ; à définir pour le scénario futur.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Évaluer plus tard la redondance avec weekday et holiday, sans choisir les features maintenant.", "sources": []}] |

### weathersit — Situation météorologique

| Champ | Contenu |
| --- | --- |
| Nom original | weathersit |
| Nom français | Situation météorologique |
| Nom anglais | Weather situation |
| Description française | Catégorie combinant nébulosité, brume et précipitations ; l’ordre décrit une sévérité grossière, sans distance numérique métrique. |
| Description anglaise | Weather category combining cloud, mist and precipitation conditions; its rough severity ordering has no metric spacing. |
| Catégorie fonctionnelle | weather |
| Type informatique observé | int64 |
| Nature statistique et sémantique | ordinal_weather_category |
| Domaine documenté | codes 1,2,3,4 ; descriptions détaillées dans les conventions |
| Domaine observé (horaire) | {"minimum": 1, "maximum": 4, "values": [1, 2, 3, 4]} |
| Valeurs distinctes | 4 |
| Unités originale et dans le dataset | {"original": null, "dataset": "code catégoriel"} |
| Codes | {"1": "Clair / peu nuageux", "2": "Brume / nuages", "3": "Pluie ou neige légère / orage possible", "4": "Conditions sévères / neige et brouillard"} |
| Exemple réel identifié par instant | {"instant": 1, "value": 1} |
| Disponibilité potentielle (hypothèse de scénario) | Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Utiliser la météo future réalisée à la place d’une prévision pourrait rendre une évaluation rétrospective irréaliste."} |
| Relations sémantiques, sans causalité prouvée | ["temp", "atemp", "hum", "windspeed"] |
| Traitements envisageables, non exécutés | Encodage catégoriel à étudier ; garder la catégorie rare 4 et ne pas imposer d’écarts métriques entre codes. |
| Précautions | Encodage catégoriel à étudier ; garder la catégorie rare 4 et ne pas imposer d’écarts métriques entre codes. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Encodage catégoriel à étudier ; garder la catégorie rare 4 et ne pas imposer d’écarts métriques entre codes.", "sources": []}] |

### temp — Température normalisée

| Champ | Contenu |
| --- | --- |
| Nom original | temp |
| Nom français | Température normalisée |
| Nom anglais | Normalized air temperature |
| Description française | Température de l’air exprimée sur une échelle normalisée ; la formule physique exacte est contradictoire entre les sources. |
| Description anglaise | Normalized air temperature with conflicting physical normalization formulas in the official sources. |
| Catégorie fonctionnelle | weather |
| Type informatique observé | float64 |
| Nature statistique et sémantique | continuous_normalized |
| Domaine documenté | réel normalisé ; intervalle [0,1] contrôlé, formule physique non résolue |
| Domaine observé (horaire) | {"minimum": 0.02, "maximum": 1.0, "values": null} |
| Valeurs distinctes | 50 |
| Unités originale et dans le dataset | {"original": "°C", "dataset": "sans dimension"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 0.24} |
| Disponibilité potentielle (hypothèse de scénario) | Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Utiliser la météo future réalisée à la place d’une prévision pourrait rendre une évaluation rétrospective irréaliste."} |
| Relations sémantiques, sans causalité prouvée | ["atemp"] |
| Traitements envisageables, non exécutés | Future interface : échelle normalisée de référence ; aucune saisie Celsius convertie automatiquement tant que la formule exacte n’est pas confirmée. |
| Précautions | Future interface : échelle normalisée de référence ; aucune saisie Celsius convertie automatiquement tant que la formule exacte n’est pas confirmée. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | UNRESOLVED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Future interface : échelle normalisée de référence ; aucune saisie Celsius convertie automatiquement tant que la formule exacte n’est pas confirmée.", "sources": []}] |

### atemp — Température ressentie normalisée

| Champ | Contenu |
| --- | --- |
| Nom original | atemp |
| Nom français | Température ressentie normalisée |
| Nom anglais | Normalized apparent temperature |
| Description française | Indicateur de température ressentie, distinct de la température de l’air ; calcul physique de ressenti non précisé, normalisation ambiguë. |
| Description anglaise | Normalized apparent temperature, distinct from air temperature; the physical apparent-temperature algorithm and exact normalization are not established here. |
| Catégorie fonctionnelle | weather |
| Type informatique observé | float64 |
| Nature statistique et sémantique | continuous_normalized |
| Domaine documenté | réel normalisé ; intervalle [0,1] contrôlé, formule physique non résolue |
| Domaine observé (horaire) | {"minimum": 0.0, "maximum": 1.0, "values": null} |
| Valeurs distinctes | 65 |
| Unités originale et dans le dataset | {"original": "°C", "dataset": "sans dimension"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 0.2879} |
| Disponibilité potentielle (hypothèse de scénario) | Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Utiliser la météo future réalisée à la place d’une prévision pourrait rendre une évaluation rétrospective irréaliste."} |
| Relations sémantiques, sans causalité prouvée | ["temp", "hum", "windspeed"] |
| Traitements envisageables, non exécutés | Même prudence pour l’interface ; ne pas inventer un calcul de température ressentie ou de conversion Celsius. |
| Précautions | Même prudence pour l’interface ; ne pas inventer un calcul de température ressentie ou de conversion Celsius. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | UNRESOLVED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Même prudence pour l’interface ; ne pas inventer un calcul de température ressentie ou de conversion Celsius.", "sources": []}] |

### hum — Humidité normalisée

| Champ | Contenu |
| --- | --- |
| Nom original | hum |
| Nom français | Humidité normalisée |
| Nom anglais | Normalized humidity |
| Description française | Humidité divisée par 100 d’après les deux descriptions ; la remise sur une échelle de pourcentage est documentable, sans protocole instrumental fourni. |
| Description anglaise | Humidity divided by 100 in both descriptions; its percentage scale can be documented, while measurement protocol is not supplied. |
| Catégorie fonctionnelle | weather |
| Type informatique observé | float64 |
| Nature statistique et sémantique | continuous_normalized |
| Domaine documenté | réel normalisé, échelle [0,1], division documentée par 100 |
| Domaine observé (horaire) | {"minimum": 0.0, "maximum": 1.0, "values": null} |
| Valeurs distinctes | 89 |
| Unités originale et dans le dataset | {"original": "%", "dataset": "sans dimension"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 0.81} |
| Disponibilité potentielle (hypothèse de scénario) | Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Utiliser la météo future réalisée à la place d’une prévision pourrait rendre une évaluation rétrospective irréaliste."} |
| Relations sémantiques, sans causalité prouvée | ["weathersit"] |
| Traitements envisageables, non exécutés | Relation documentaire pourcentage = 100 × hum ; aucune fonction de conversion ni transformation produite ici. |
| Précautions | Relation documentaire pourcentage = 100 × hum ; aucune fonction de conversion ni transformation produite ici. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Relation documentaire pourcentage = 100 × hum ; aucune fonction de conversion ni transformation produite ici.", "sources": []}] |

### windspeed — Vitesse du vent normalisée

| Champ | Contenu |
| --- | --- |
| Nom original | windspeed |
| Nom français | Vitesse du vent normalisée |
| Nom anglais | Normalized wind speed |
| Description française | Vitesse du vent divisée par 67 ; le coefficient est documenté mais l’unité physique d’origine n’est pas précisée par les sources consultées. |
| Description anglaise | Wind speed divided by 67; the coefficient is documented but the original physical unit is unspecified in consulted sources. |
| Catégorie fonctionnelle | weather |
| Type informatique observé | float64 |
| Nature statistique et sémantique | continuous_normalized |
| Domaine documenté | réel normalisé, échelle [0,1], division documentée par 67 |
| Domaine observé (horaire) | {"minimum": 0.0, "maximum": 0.8507, "values": null} |
| Valeurs distinctes | 30 |
| Unités originale et dans le dataset | {"original": null, "dataset": "sans dimension"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 0.0} |
| Disponibilité potentielle (hypothèse de scénario) | Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo. |
| Risque de fuite | {"level": "CONDITIONAL", "reason": "Utiliser la météo future réalisée à la place d’une prévision pourrait rendre une évaluation rétrospective irréaliste."} |
| Relations sémantiques, sans causalité prouvée | ["weathersit"] |
| Traitements envisageables, non exécutés | 67 × windspeed revient à l’échelle d’origine inconnue ; ne pas afficher km/h, m/s ou mph sans preuve. |
| Précautions | 67 × windspeed revient à l’échelle d’origine inconnue ; ne pas afficher km/h, m/s ou mph sans preuve. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | UNRESOLVED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Conditionnelle : observation au moment courant ou prévision disponible à l’horizon choisi ; les CSV ne fournissent pas des prévisions météo.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "67 × windspeed revient à l’échelle d’origine inconnue ; ne pas afficher km/h, m/s ou mph sans preuve.", "sources": []}] |

### casual — Locations des usagers occasionnels

| Champ | Contenu |
| --- | --- |
| Nom original | casual |
| Nom français | Locations des usagers occasionnels |
| Nom anglais | Casual-user rental count |
| Description française | Nombre de locations d’usagers non enregistrés dans l’intervalle, composante directe du total cnt ; ce n’est pas un nombre d’usagers uniques établi. |
| Description anglaise | Rental count for casual users during the interval, directly contributing to cnt; it is not an established count of unique people. |
| Catégorie fonctionnelle | count_component |
| Type informatique observé | int64 |
| Nature statistique et sémantique | discrete_count |
| Domaine documenté | entier >= 0 |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 367, "values": null} |
| Valeurs distinctes | 322 |
| Unités originale et dans le dataset | {"original": "location de vélo", "dataset": "locations par observation horaire"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 3} |
| Disponibilité potentielle (hypothèse de scénario) | Non disponible pour l’heure future avant réalisation des locations. |
| Risque de fuite | {"level": "DIRECT_TARGET_COMPONENT", "reason": "casual et registered reconstruisent exactement cnt ; exclusion permanente du modèle principal."} |
| Relations sémantiques, sans causalité prouvée | ["registered", "cnt"] |
| Traitements envisageables, non exécutés | Exclusion du modèle principal déjà imposée par AGENTS ; aucune sélection supplémentaire des autres variables. |
| Précautions | Exclusion du modèle principal déjà imposée par AGENTS ; aucune sélection supplémentaire des autres variables. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Non disponible pour l’heure future avant réalisation des locations.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Exclusion du modèle principal déjà imposée par AGENTS ; aucune sélection supplémentaire des autres variables.", "sources": []}] |

### registered — Locations des usagers enregistrés

| Champ | Contenu |
| --- | --- |
| Nom original | registered |
| Nom français | Locations des usagers enregistrés |
| Nom anglais | Registered-user rental count |
| Description française | Nombre de locations d’usagers enregistrés dans l’intervalle ; composante directe du total, pas un nombre distinct de personnes établi. |
| Description anglaise | Rental count for registered users during the interval, directly contributing to the total rather than an established unique-person count. |
| Catégorie fonctionnelle | count_component |
| Type informatique observé | int64 |
| Nature statistique et sémantique | discrete_count |
| Domaine documenté | entier >= 0 |
| Domaine observé (horaire) | {"minimum": 0, "maximum": 886, "values": null} |
| Valeurs distinctes | 776 |
| Unités originale et dans le dataset | {"original": "location de vélo", "dataset": "locations par observation horaire"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 13} |
| Disponibilité potentielle (hypothèse de scénario) | Non disponible pour l’heure future avant réalisation des locations. |
| Risque de fuite | {"level": "DIRECT_TARGET_COMPONENT", "reason": "casual et registered reconstruisent exactement cnt ; exclusion permanente du modèle principal."} |
| Relations sémantiques, sans causalité prouvée | ["casual", "cnt"] |
| Traitements envisageables, non exécutés | Exclusion du modèle principal déjà imposée par AGENTS ; ne pas utiliser une valeur réalisée future comme entrée. |
| Précautions | Exclusion du modèle principal déjà imposée par AGENTS ; ne pas utiliser une valeur réalisée future comme entrée. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | False |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Non disponible pour l’heure future avant réalisation des locations.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "Exclusion du modèle principal déjà imposée par AGENTS ; ne pas utiliser une valeur réalisée future comme entrée.", "sources": []}] |

### cnt — Nombre total de locations

| Champ | Contenu |
| --- | --- |
| Nom original | cnt |
| Nom français | Nombre total de locations |
| Nom anglais | Total rental count |
| Description française | Nombre total de locations effectivement observées durant l’heure ; proxy de demande réalisée, sans mesure directe de demande non satisfaite. |
| Description anglaise | Total observed rentals during the hour, a proxy for realized demand rather than a direct measure of unmet demand. |
| Catégorie fonctionnelle | target |
| Type informatique observé | int64 |
| Nature statistique et sémantique | discrete_count |
| Domaine documenté | entier >= 0 ; cible de régression |
| Domaine observé (horaire) | {"minimum": 1, "maximum": 977, "values": null} |
| Valeurs distinctes | 869 |
| Unités originale et dans le dataset | {"original": "location de vélo", "dataset": "locations par observation horaire"} |
| Codes | inconnue / non applicable (null) |
| Exemple réel identifié par instant | {"instant": 1, "value": 16} |
| Disponibilité potentielle (hypothèse de scénario) | Inconnue avant l’heure à prédire ; observée après réalisation des locations. |
| Risque de fuite | {"level": "TARGET", "reason": "Cible à estimer, jamais une entrée de sa propre prédiction."} |
| Relations sémantiques, sans causalité prouvée | ["casual", "registered"] |
| Traitements envisageables, non exécutés | La régression produira une estimation continue ; politique d’arrondi d’affichage et de prédictions négatives à décider plus tard, sans modifier la cible. |
| Précautions | La régression produira une estimation continue ; politique d’arrondi d’affichage et de prédictions négatives à décider plus tard, sans modifier la cible. Les statuts portent sur la documentation ; ils ne constituent pas une sélection de features. |
| Statut documentaire | CONFIRMED |
| Sources consultées | ["R", "U", "H"] |
| Variable cible | True |
| Nature des preuves | [{"kind": "DOCUMENTED", "text": "Définition et codage relus dans les sources R/U ; contradictions conservées dans les investigations.", "sources": ["R", "U"]}, {"kind": "OBSERVED", "text": "Type, domaine, cardinalité et exemple recalculés sur le CSV horaire, sans transformation enregistrée.", "sources": ["H"]}, {"kind": "DEDUCED", "text": "Nature statistique et relations interprétées à partir de la définition ; ne prouvent pas une relation causale.", "sources": ["R", "H"]}, {"kind": "HYPOTHESIS", "text": "Inconnue avant l’heure à prédire ; observée après réalisation des locations.", "sources": []}, {"kind": "PROJECT_CONVENTION", "text": "La régression produira une estimation continue ; politique d’arrondi d’affichage et de prédictions négatives à décider plus tard, sans modifier la cible.", "sources": []}] |

## 6. Correspondances calendaires

| Variable | Codes |
| --- | --- |
| yr | {"0": "2011", "1": "2012"} |
| mnth | {"1": "janvier", "2": "février", "3": "mars", "4": "avril", "5": "mai", "6": "juin", "7": "juillet", "8": "août", "9": "septembre", "10": "octobre", "11": "novembre", "12": "décembre"} |
| hr | {"0": "00:00 (code horaire)", "1": "01:00 (code horaire)", "2": "02:00 (code horaire)", "3": "03:00 (code horaire)", "4": "04:00 (code horaire)", "5": "05:00 (code horaire)", "6": "06:00 (code horaire)", "7": "07:00 (code horaire)", "8": "08:00 (code horaire)", "9": "09:00 (code horaire)", "10": "10:00 (code horaire)", "11": "11:00 (code horaire)", "12": "12:00 (code horaire)", "13": "13:00 (code horaire)", "14": "14:00 (code horaire)", "15": "15:00 (code horaire)", "16": "16:00 (code horaire)", "17": "17:00 (code horaire)", "18": "18:00 (code horaire)", "19": "19:00 (code horaire)", "20": "20:00 (code horaire)", "21": "21:00 (code horaire)", "22": "22:00 (code horaire)", "23": "23:00 (code horaire)"} |
| weekday | {"0": "dimanche", "1": "lundi", "2": "mardi", "3": "mercredi", "4": "jeudi", "5": "vendredi", "6": "samedi"} |
| holiday | {"0": "non férié", "1": "férié (Washington D.C.)"} |
| workingday | {"0": "non ouvrable", "1": "ouvrable"} |

Les mois sont 1=janvier à 12=décembre ; yr=0/1 correspond à 2011/2012. Les limites de hr, mnth et weekday sont cycliques, pas des distances linéaires. Aucun encodage appliqué.
Les indicateurs holiday sont ceux du calendrier historique de Washington D.C. référencé par le Readme, jamais ceux du Maroc. La cohérence des codes avec les dates et workingday est vérifiée ; la vérité de chaque jour férié n’a pas été revalidée contre une archive externe DCHR.

| Fichier | Lignes | Année correcte | Mois correct | Weekday correct | Workingday correct |
| --- | --- | --- | --- | --- | --- |
| hour.csv | 17379 | 17379 | 17379 | 17379 | 17379 |
| day.csv | 731 | 731 | 731 | 731 | 731 |

## 7. Catégories météorologiques

| Code | Définition officielle reformulée (R) | Anglais concis | Affichage proposé | Limite | Heures | Jours |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Temps clair ou peu nuageux, avec des variantes de nébulosité partielle. | Clear to partly cloudy. | Clair / peu nuageux | Regroupe plusieurs niveaux de nébulosité ; ne garantit pas un ciel sans nuage. | 11413 | 463 |
| 2 | Brume seule ou associée à un ciel nuageux, à des nuages fragmentés ou à peu de nuages. | Mist, possibly with cloud cover. | Brume / nuages | La brume est une composante de la définition, pas simplement un ciel couvert. | 4544 | 247 |
| 3 | Neige légère, pluie légère avec orage et nuages épars, ou pluie légère avec nuages épars. | Light snow or light rain, possibly with thunderstorms. | Pluie ou neige légère / orage possible | Ne pas réduire à la pluie ; la catégorie inclut neige et certaines situations orageuses. | 1419 | 21 |
| 4 | Forte pluie avec granules de glace, orage et brume, ou neige et brouillard. | Severe rain/ice/thunderstorm/mist, or snow and fog. | Conditions sévères / neige et brouillard | Les phénomènes sont regroupés ; un code ne prouve pas leur présence simultanée. | 3 | 0 |
La catégorie 4 est rare : 3 observations horaires, aucune journalière. Aucune catégorie supprimée ; aucun effet sur cnt calculé.

## 8. Normalisation météorologique

Température réelle = température de l’air ; température ressentie = indice d’apparence thermique, dont l’algorithme physique n’est pas fourni. Les deux valeurs du CSV sont déjà normalisées.
Les formules suivantes sont des descriptions séparées des sources et des inverses algébriques candidates, pas des fonctions de conversion validées.
```json
{
  "temp": {
    "readme_definition": "Normalized temperature in Celsius. The values are divided to 41 (max)",
    "readme_formula": "temp = T_C / 41",
    "readme_scope": "Description commune aux fichiers, sans précision horaire/journalière spécifique.",
    "uci_formula": "temp = (T_C + 8) / 47",
    "uci_parameters": {
      "t_min": -8,
      "t_max": 39
    },
    "uci_scope": "Explicitement échelle horaire ; aucune extension au journalier prouvée.",
    "inverse_candidates": {
      "readme": "T_C = 41 * temp",
      "uci": "T_C = 47 * temp - 8"
    },
    "status": "UNRESOLVED",
    "reliable_inverse_confirmed": false
  },
  "atemp": {
    "readme_definition": "Normalized feeling temperature in Celsius. The values are divided to 50 (max)",
    "readme_formula": "atemp = A_C / 50",
    "readme_scope": "Description commune, portée spécifique non précisée.",
    "uci_formula": "atemp = (A_C + 16) / 66",
    "uci_parameters": {
      "t_min": -16,
      "t_max": 50
    },
    "uci_scope": "Explicitement échelle horaire ; extension au journalier non établie.",
    "inverse_candidates": {
      "readme": "A_C = 50 * atemp",
      "uci": "A_C = 66 * atemp - 16"
    },
    "status": "UNRESOLVED",
    "reliable_inverse_confirmed": false
  },
  "hum": {
    "formula": "hum = H_percent / 100",
    "justified_algebraic_inverse": "H_percent = 100 * hum",
    "inverse_evidence_kind": "DEDUCED",
    "status": "CONFIRMED",
    "physical_measurement_protocol": null
  },
  "windspeed": {
    "formula": "windspeed = W_original / 67",
    "justified_scale_inverse": "W_original = 67 * windspeed",
    "inverse_evidence_kind": "DEDUCED",
    "coefficient_status": "CONFIRMED",
    "physical_unit": null,
    "status": "UNRESOLVED"
  }
}
```
La conformité [0,1] ne prouve aucune formule. Ne pas convertir en Celsius dans la future interface sans confirmation supplémentaire ; conserver l’échelle normalisée comme référence. Humidité : échelle en pourcentage par multiplication documentaire par 100. Vent : retour possible à l’échelle d’origine par 67, sans unité physique établie. Aucune fonction de conversion créée.

## 9. Contradictions documentaires et diagnostic des saisons

| Code | Readme exact | Page UCI | Interprétation empirique | Affichage prudent |
| --- | --- | --- | --- | --- |
| 1 | springer | winter | hiver | Season 1 |
| 2 | summer | spring | printemps | Season 2 |
| 3 | fall | summer | été | Season 3 |
| 4 | winter | fall | automne | Season 4 |

| Année | Code | Début observé | Fin observée |
| --- | --- | --- | --- |
| 2011 | 1 | 2011-01-01 | 2011-03-20 |
| 2011 | 2 | 2011-03-21 | 2011-06-20 |
| 2011 | 3 | 2011-06-21 | 2011-09-22 |
| 2011 | 4 | 2011-09-23 | 2011-12-20 |
| 2011 | 1 | 2011-12-21 | 2011-12-31 |
| 2012 | 1 | 2012-01-01 | 2012-03-20 |
| 2012 | 2 | 2012-03-21 | 2012-06-20 |
| 2012 | 3 | 2012-06-21 | 2012-09-22 |
| 2012 | 4 | 2012-09-23 | 2012-12-20 |
| 2012 | 1 | 2012-12-21 | 2012-12-31 |
Les 17379 observations horaires portent le même code que leur date dans day.csv. Les codes observés par mois sont {"1": [1, 2, 3, 12], "2": [3, 4, 5, 6], "3": [6, 7, 8, 9], "4": [9, 10, 11, 12]} : certains mois contiennent deux codes, donc le mois seul ne suffit pas.
Transitions observées séparément dans chaque année : 21 mars (1→2), 21 juin (2→3), 23 septembre (3→4), 21 décembre (4→1). Les périodes 1 incluent le début et la fin de chaque année. Le rapprochement hiver/printemps/été/automne de la page UCI est le plus cohérent empiriquement avec ce calendrier de l’hémisphère Nord ; ce n’est ni une vérification astronomique des équinoxes ni une confirmation des auteurs corrigeant le Readme.
Convention de présentation : Season 1–4 reste neutre ; une explication peut montrer la correspondance UCI comme EMPIRICALLY_SUPPORTED avec l’avertissement. Codes originaux inchangés.

## 10. Relations entre variables

dteday détermine les codes calendaires observés ; workingday vaut 1 hors week-end et hors holiday. season présente des transitions au sein des mois. Les deux compteurs composent cnt. Les liens de temp/atemp/hum/windspeed sont sémantiques, sans causalité ni corrélation estimée ici.

## 11. Cible et Data Leakage

cnt = casual + registered est vérifié sur les 17 379 heures et les 731 jours à l’étape 1.2. casual et registered sont exclus du modèle principal par AGENTS ; aucune décision définitive sur les autres entrées. La météo future observée ne doit pas remplacer silencieusement une prévision disponible au moment de prédire.
cnt est un compte discret ; le projet reste une régression dont la sortie sera continue. Arrondi d’affichage et gestion des prédictions négatives seront définis ultérieurement. Le dataset décrit les locations réalisées, pas directement les demandes refusées, les ruptures de stock ou la demande non satisfaite.

## 12. Exemples réels

Chaque fiche donne la valeur de la première observation (instant=1), vérifiée contre le CSV. Deux observations réelles complètes :
| instant | dteday | season | yr | mnth | hr | holiday | weekday | workingday | weathersit | temp | atemp | hum | windspeed | casual | registered | cnt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2011-01-01 | 1 | 0 | 1 | 0 | 0 | 6 | 0 | 1 | 0.24 | 0.2879 | 0.81 | 0.0 | 3 | 13 | 16 |
| 17379 | 2012-12-31 | 1 | 1 | 12 | 23 | 0 | 1 | 1 | 1 | 0.26 | 0.2727 | 0.65 | 0.1343 | 12 | 37 | 49 |

## 13. Limites et recommandations

Cellule manquante = champ absent dans une ligne ; créneau absent = aucune ligne ; zéro location = ligne présente avec cnt=0. hour.csv ne contient aucun cnt=0 observé.
17 544 créneaux naïfs, 17 379 lignes, 165 absences et 76 jours incomplets. Proposition future : conserver les observations existantes sans générer artificiellement les heures absentes, sauf justification ultérieure. Aucune imputation n’est réalisée. Les absences ne prouvent pas des zéros ; le fuseau et les effets DST ne sont pas résolus.
Aucune hypothèse d’unité du vent, aucun choix de formule thermique pour simple plausibilité, aucune sélection définitive de features. Les disponibilités à la prédiction sont des hypothèses de scénario à valider. La période et la ville historiques limitent la portée du dataset.

## 14. Références effectivement consultées

- **R** — Readme original UCI ; data/raw/Readme.txt ; consultation 2026-12-16 (Africa/Casablanca). Contenu intégral lu ; source originale inchangée.
- **U** — Page officielle UCI 275 ; https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset ; consultation 2026-12-16 (Africa/Casablanca). Page et tableau de variables consultés.
- **D** — DOI officiel du dataset ; https://doi.org/10.24432/C5W894 ; consultation 2026-12-16 (Africa/Casablanca). Ouverture directe impossible dans le navigateur de recherche ; DOI confirmé sur UCI, aucune définition supplémentaire tirée du résolveur.
- **P** — Fanaee-T et Gama, Event labeling combining ensemble detectors and background knowledge ; https://link.springer.com/article/10.1007/s13748-013-0040-3 ; consultation 2026-12-16 (Africa/Casablanca). Résumé, références et notice accessibles ; texte intégral sous abonnement non consulté. Publication en ligne 2013, volume 2014. Ne confirme pas ici les formules météo.
- **H** — CSV horaire original ; data/raw/hour.csv ; consultation 2026-12-16 (Africa/Casablanca). Lecture locale uniquement, domaines et exemples calculés.
- **J** — CSV journalier original ; data/raw/day.csv ; consultation 2026-12-16 (Africa/Casablanca). Référence sémantique et calendaire uniquement.
- **Q** — Audit qualité validé 1.2 ; reports/data_quality_report.json ; consultation 2026-12-16 (Africa/Casablanca). Rapport conservé inchangé.

La publication a seulement été consultée en aperçu ; aucun texte intégral n’a été acquis. Le DOI du dataset n’a pas été directement résolu par l’outil de recherche, mais il est explicitement lié sur UCI. Aucun notebook Kaggle/GitHub utilisé comme preuve.

### Validation réelle de l’étape 1.3

Statut : **PASS**. Le validateur a été exécuté depuis la racine et depuis `.venv`, code 0.

```powershell
.\.venv\Scripts\python.exe scripts/validate_data_dictionary.py
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.venv/.step13-validation/full-tmp -o cache_dir=.venv/.step13-validation/full-cache
.\.venv\Scripts\python.exe -m pip check
```

Les chemins temporaires ci-dessus correspondent au contrôle réalisé ; choisir un dossier dédié neuf pour une prochaine exécution. Aucun test désactivé.

Sortie complète de pytest (chemins personnels remplacés par la racine relative) :

```text
============================= test session starts =============================
platform win32 -- Python 3.13.15, pytest-9.2.0, pluggy-1.7.0 -- .\.venv\Scripts\python.exe
cachedir: .venv\.step13-validation\full-cache
rootdir: .
plugins: anyio-4.16.0, platformdirs-4.14.9
collecting ... collected 105 items

tests/test_data_dictionary.py::test_seventeen_unique_ordered_variables PASSED [  0%]
tests/test_data_dictionary.py::test_duplicate_names_detected PASSED      [  1%]
tests/test_data_dictionary.py::test_header_order_mismatch PASSED         [  2%]
tests/test_data_dictionary.py::test_missing_variable PASSED              [  3%]
tests/test_data_dictionary.py::test_missing_required_field PASSED        [  4%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-inconnu-s\xe9mantique] PASSED [  5%]
tests/test_data_dictionary.py::test_invalid_contract_fields[semantic_type-continuous_normalized-s\xe9mantique] PASSED [  6%]
tests/test_data_dictionary.py::test_invalid_contract_fields[category-unknown-cat\xe9gorie] PASSED [  7%]
tests/test_data_dictionary.py::test_invalid_contract_fields[documentation_status-MAYBE-statut] PASSED [  8%]
tests/test_data_dictionary.py::test_invalid_contract_fields[distinct_count-999-cardinalit\xe9] PASSED [  9%]
tests/test_data_dictionary.py::test_invalid_contract_fields[storage_type-float64-stockage] PASSED [ 10%]
tests/test_data_dictionary.py::test_invalid_contract_fields[sources-value6-source] PASSED [ 11%]
tests/test_data_dictionary.py::test_observed_domain_mismatch PASSED      [ 12%]
tests/test_data_dictionary.py::test_categorical_codes_incomplete PASSED  [ 13%]
tests/test_data_dictionary.py::test_nonexistent_example PASSED           [ 14%]
tests/test_data_dictionary.py::test_example_must_match_its_record PASSED [ 15%]
tests/test_data_dictionary.py::test_target_identification PASSED         [ 16%]
tests/test_data_dictionary.py::test_direct_leakage_components[casual] PASSED [ 17%]
tests/test_data_dictionary.py::test_direct_leakage_components[registered] PASSED [ 18%]
tests/test_data_dictionary.py::test_valid_strict_json PASSED             [ 19%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[NaN] PASSED [ 20%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[Infinity] PASSED [ 20%]
tests/test_data_dictionary.py::test_nonstandard_json_rejected[-Infinity] PASSED [ 21%]
tests/test_data_dictionary.py::test_duplicate_json_keys_rejected PASSED  [ 22%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[C:\\private\\source.csv] PASSED [ 23%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[/home/member/source.csv] PASSED [ 24%]
tests/test_data_dictionary.py::test_absolute_paths_rejected[\\\\server\\share\\source.csv] PASSED [ 25%]
tests/test_data_dictionary.py::test_unknown_information_can_remain_null PASSED [ 26%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[season] PASSED [ 27%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[temp] PASSED [ 28%]
tests/test_data_dictionary.py::test_documented_ambiguities_are_accepted[atemp] PASSED [ 29%]
tests/test_data_dictionary.py::test_unresolved_without_precaution_rejected PASSED [ 30%]
tests/test_data_dictionary.py::test_validation_preserves_inputs PASSED   [ 31%]
tests/test_data_dictionary.py::test_cli_returns_nonzero_on_invalid_dictionary PASSED [ 32%]
tests/test_data_inspection.py::test_conforming_dataset PASSED            [ 33%]
tests/test_data_inspection.py::test_required_column_missing PASSED       [ 34%]
tests/test_data_inspection.py::test_invalid_numeric_type PASSED          [ 35%]
tests/test_data_inspection.py::test_missing_value PASSED                 [ 36%]
tests/test_data_inspection.py::test_infinite_value PASSED                [ 37%]
tests/test_data_inspection.py::test_exact_duplicate PASSED               [ 38%]
tests/test_data_inspection.py::test_duplicate_identifier PASSED          [ 39%]
tests/test_data_inspection.py::test_duplicate_timestamp PASSED           [ 40%]
tests/test_data_inspection.py::test_hour_outside_domain PASSED           [ 40%]
tests/test_data_inspection.py::test_invalid_category PASSED              [ 41%]
tests/test_data_inspection.py::test_negative_counter PASSED              [ 42%]
tests/test_data_inspection.py::test_invalid_date PASSED                  [ 43%]
tests/test_data_inspection.py::test_missing_hour PASSED                  [ 44%]
tests/test_data_inspection.py::test_duplicate_does_not_hide_gap PASSED   [ 45%]
tests/test_data_inspection.py::test_incorrect_count_relation PASSED      [ 46%]
tests/test_data_inspection.py::test_incorrect_workingday PASSED          [ 47%]
tests/test_data_inspection.py::test_calendar_relationship[yr-1-year] PASSED [ 48%]
tests/test_data_inspection.py::test_calendar_relationship[mnth-2-month] PASSED [ 49%]
tests/test_data_inspection.py::test_calendar_relationship[weekday-2-weekday] PASSED [ 50%]
tests/test_data_inspection.py::test_weekday_convention_sunday_zero PASSED [ 51%]
tests/test_data_inspection.py::test_daily_aggregation_matches PASSED     [ 52%]
tests/test_data_inspection.py::test_daily_aggregation_differs PASSED     [ 53%]
tests/test_data_inspection.py::test_dates_only_in_one_file PASSED        [ 54%]
tests/test_data_inspection.py::test_input_frames_preserved PASSED        [ 55%]
tests/test_data_inspection.py::test_csv_readonly_and_textual_missing PASSED [ 56%]
tests/test_data_inspection.py::test_malformed_csv_detected PASSED        [ 57%]
tests/test_data_inspection.py::test_duplicate_csv_columns_detected PASSED [ 58%]
tests/test_data_inspection.py::test_noninteger_counter PASSED            [ 59%]
tests/test_data_inspection.py::test_missing_calendar_day_reported PASSED [ 60%]
tests/test_data_inspection.py::test_valid_json_reports_and_missing_csv PASSED [ 60%]
tests/test_data_inspection.py::test_nonfinite_json_serialization PASSED  [ 61%]
tests/test_data_inspection.py::test_integrity_mismatch_stops_inspection PASSED [ 62%]
tests/test_download_dataset.py::test_valid_zip PASSED                    [ 63%]
tests/test_download_dataset.py::test_sha256_known_bytes PASSED           [ 64%]
tests/test_download_dataset.py::test_invalid_archive PASSED              [ 65%]
tests/test_download_dataset.py::test_only_authorized_files_extracted PASSED [ 66%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[../outside.txt] PASSED [ 67%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[/absolute.txt] PASSED [ 68%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[C:/outside.txt] PASSED [ 69%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[..\\outside.txt] PASSED [ 70%]
tests/test_download_dataset.py::test_dangerous_paths_rejected[\\\\server\\share\\file] PASSED [ 71%]
tests/test_download_dataset.py::test_missing_file_rejected PASSED        [ 72%]
tests/test_download_dataset.py::test_original_bytes_preserved PASSED     [ 73%]
tests/test_download_dataset.py::test_preexisting_different_file_preserved PASSED [ 74%]
tests/test_download_dataset.py::test_crc_corruption_rejected PASSED      [ 75%]
tests/test_download_dataset.py::test_second_execution_does_not_download PASSED [ 76%]
tests/test_environment.py::test_direct_dependency_import[numpy] PASSED   [ 77%]
tests/test_environment.py::test_direct_dependency_import[pandas] PASSED  [ 78%]
tests/test_environment.py::test_direct_dependency_import[matplotlib] PASSED [ 79%]
tests/test_environment.py::test_direct_dependency_import[seaborn] PASSED [ 80%]
tests/test_environment.py::test_direct_dependency_import[sklearn] PASSED [ 80%]
tests/test_environment.py::test_direct_dependency_import[jupyterlab] PASSED [ 81%]
tests/test_environment.py::test_direct_dependency_import[ipykernel] PASSED [ 82%]
tests/test_environment.py::test_direct_dependency_import[nbconvert] PASSED [ 83%]
tests/test_environment.py::test_direct_dependency_import[streamlit] PASSED [ 84%]
tests/test_environment.py::test_direct_dependency_import[plotly] PASSED  [ 85%]
tests/test_environment.py::test_direct_dependency_import[pytest] PASSED  [ 86%]
tests/test_environment.py::test_numpy_vector_addition PASSED             [ 87%]
tests/test_environment.py::test_pandas_mean PASSED                       [ 88%]
tests/test_environment.py::test_mean_absolute_error PASSED               [ 89%]
tests/test_environment.py::test_plotly_json_serialization PASSED         [ 90%]
tests/test_manim_environment.py::test_manim_import_origin PASSED         [ 91%]
tests/test_manim_environment.py::test_manim_classes_available[Scene] PASSED [ 92%]
tests/test_manim_environment.py::test_manim_classes_available[MathTex] PASSED [ 93%]
tests/test_manim_environment.py::test_manim_classes_available[Axes] PASSED [ 94%]
tests/test_manim_environment.py::test_manim_classes_available[Dot] PASSED [ 95%]
tests/test_manim_environment.py::test_circle_creation PASSED             [ 96%]
tests/test_manim_environment.py::test_cairo_and_pango_components PASSED  [ 97%]
tests/test_manim_environment.py::test_video_components PASSED            [ 98%]
tests/test_manim_environment.py::test_latex_executable_available[latex] PASSED [ 99%]
tests/test_manim_environment.py::test_latex_executable_available[dvisvgm] PASSED [100%]

============================= 105 passed in 5.73s =============================
```

Sortie de pip check :

```text
No broken requirements found.
```

Les cinq sources sont identiques octet par octet à l’état initial ; les rapports antérieurs, requirements, anciennes sources et tests sont conservés. Les 146 versions applicatives et pip sont inchangés. Aucun fichier indexé, commit, dépôt distant ou donnée traitée.
