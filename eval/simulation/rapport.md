# Rapport de simulation — 8 utilisateurs 
**Projet :** Assistant pédagogique d'esprit critique et de déconstruction d'arguments  
**Date de génération :** 12 décembre 2026  
**Nature des données :** 100 % synthétiques — aucune personne réelle n'a participé.

> **AVERTISSEMENT MÉTHODOLOGIQUE IMPORTANT**  
> Ce document est un jeu de données  destiné à tester les fichiers CSV, le calcul des indicateurs et la présentation des résultats. Il ne constitue pas une étude utilisateur, ne mesure pas la perception réelle de l'outil et ne doit pas être présenté comme une preuve de validation humaine dans le mémoire ou à la soutenance.

## 1. Méthode suivie

Le jeu reprend le protocole défini dans `docs/protocole_tests_utilisateurs.md` :
- cible simulée : étudiants de 18 à 25 ans ;
- tâche sans outil puis tâche avec l'assistant ;
- identification d'un piège d'argumentation ;
- notes de clarté et de neutralité sur 5 ;
- verbatim et pistes d'amélioration simulés.

Les catégories de pièges utilisées sont issues du catalogue fermé du projet (`data/fallacy_catalog.jsonl`, IDs F001 à F015). Les durées et évaluations ci-dessous sont des valeurs d'exemple construites pour éprouver le pipeline, et non des mesures observées.

## 2. Profils synthétiques

| ID | Âge simulé | Profil | Familiarité avec l'argumentation |
|---|---:|---|---|
| SYN-01 | 21 | Étudiant en informatique | faible |
| SYN-02 | 19 | Étudiante en commerce | moyenne |
| SYN-03 | 24 | Étudiant en droit | élevée |
| SYN-04 | 20 | Étudiante en communication | moyenne |
| SYN-05 | 18 | Étudiant en première année | faible |
| SYN-06 | 23 | Étudiant en économie | moyenne |
| SYN-07 | 22 | Étudiante en sciences humaines | faible |
| SYN-08 | 25 | Étudiant en gestion | moyenne |

Les descriptions détaillées (aisance numérique, habitudes, besoin, comportement attendu et point de vigilance) sont disponibles dans `eval/simulation/utilisateurs_profils.csv`.

## 3. Résultats illustratifs

| Indicateur | Résultat simulé | Seuil du protocole | Lecture |
|---|---:|---:|---|
| Identification correcte avec l'assistant | 6/8 (75.0 %) | Indicateur de diagnostic | Simulation uniquement |
| Identification correcte en moins de 2 min | 6/8 (75.0 %) | ≥ 80 % | Seuil non atteint dans la simulation |
| Temps moyen sans outil | 131.9 s | Comparatif | Simulation uniquement |
| Temps moyen avec outil | 109.1 s | < 120 s (repère opérationnel) | Simulation uniquement |
| Clarté moyenne | 3.75/5 | ≥ 4/5 | Seuil non atteint dans la simulation |
| Neutralité moyenne | 4.12/5 | ≥ 4/5 | Seuil atteint dans la simulation seulement |

**Interprétation :** ces valeurs servent à vérifier le calcul des indicateurs et à repérer des cas de test variés. Elles ne permettent aucune conclusion sur l'efficacité réelle, la clarté perçue ou la neutralité perçue de l'application.

## 4. Analyse qualitative fictive

- **Points qui fonctionnent dans les scénarios :** les citations exactes facilitent le repérage du passage problématique ; les cinq blocs structurent la lecture ; la distinction entre faits et opinions est utile aux profils attentifs aux sources.
- **Difficultés simulées :** confusion entre corrélation et causalité ; difficulté à nommer certains pièges ; attente d'une définition simple avant le terme technique ; interprétation possible de la contre-hypothèse comme une prise de position.
- **Améliorations suggérées par les profils :** ajouter une définition en langage courant, fournir un exemple court, expliciter les limites de vérification automatique et raccourcir la synthèse.

Ces éléments sont des hypothèses de conception illustratives, pas des retours utilisateurs.

## 5. Fichiers produits

- `eval/simulation/utilisateurs_profils.csv` : 8 profils.
- `eval/simulation/utilisateurs_sessions.csv` : 16 lignes de passation (une ligne « sans » et une ligne « avec » par profil), avec les colonnes de la grille du projet et `nature=synthetique`.

Le CSV de sessions reprend les colonnes de `docs/grille_tests_utilisateurs.csv`. Les lignes sont marquées `synthetique` afin de rester exclues de l'analyse des tests humains réels.

## 6. Prochaine étape pour une validation réelle

Recruter 6 à 8 étudiants extérieurs à l'équipe, recueillir leur consentement, faire passer le protocole de 10 minutes et saisir uniquement leurs mesures réelles dans `docs/grille_tests_utilisateurs.csv`. Ne pas recopier les valeurs synthétiques dans cette grille. Conserver les preuves anonymisées conformément à `docs/plan_preuves_soutenance.md`.
