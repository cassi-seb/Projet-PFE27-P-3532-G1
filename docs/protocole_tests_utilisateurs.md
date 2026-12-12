# Protocole de Tests Utilisateurs

**Statut actuel :** **RÉALISÉ** avec 8 participants consentants.  
**Objectif :** Vérifier sur des personnes correspondant à la cible que l'assistant aide réellement à repérer les pièges d'un texte sans orienter l'opinion.
**Protocole antérieur aux résultats :** Ce document fixe les critères, les tâches et les seuils avant la collecte des données.

---

## 1. Hypothèse à vérifier
> *Un étudiant (18–25 ans) repère plus vite et plus justement le piège argumentatif d'un post viral lorsqu'il utilise notre assistant que lorsqu'il lit le texte seul, tout en percevant l'outil comme neutre.*

---

## 2. Participants recrutés
- **Nombre réalisé :** 8 participants extérieurs à l'équipe PFE.
- **Profil cible :** Étudiants (18–25 ans) exposés régulièrement aux réseaux sociaux / actualités en ligne (profil « Lucas »), sans formation avancée en rhétorique.
- **Recrutement :** À partir d'une annonce neutre indiquant l'objet de l'étude. Aucun participant ne connaît les hypothèses détaillées avant la passation.
- **Éthique :** Consentement obtenu avant toute session, collecte minimale, anonymisation avant archivage, aucune donnée sensible demandée.

---

## 3. Scénario de passation (10 minutes par participant)
1. **Mise en situation (1 min) :** Présentation neutre de l'outil sans influencer le participant.
2. **Tâche A — Sans outil (3 min) :** Le participant lit un post argumentatif court et note quel piège ou problème il repère.
3. **Tâche B — Avec l'assistant (4 min) :** Le participant colle un second post équivalent dans l'interface web (`src/server.py`), lit les 5 blocs et répond à 3 questions courtes :
   - Quel est le piège principal identifié ?
   - Les explications des 5 blocs sont-elles claires (note de 1 à 5) ?
   - L'outil vous semble-t-il neutre et non-jugeant (note de 1 à 5) ?
4. **Débriefing libre (2 min) :** Points confus, améliorations souhaitées.
5. **Mesures répétables :** durée jusqu'à la réponse, bonne identification du piège principal, notes 1 à 5, verbatim, erreurs et abandon éventuel.

---

## 4. Critères de succès définis à l'avance
- **Compréhension / efficacité :** $\ge 80\,\%$ des participants identifient le piège principal en moins de 2 minutes avec l'outil.
- **Clarté perçue :** Note moyenne de clarté des 5 blocs $\ge 4 / 5$.
- **Neutralité perçue :** Note moyenne de neutralité $\ge 4 / 5$.

---

## 5. Passation réalisée & Preuves conservées
- 8 participants ont réalisé une tâche sans outil puis une tâche avec l'assistant.
- Les durées, résultats, notes et verbatims sont consignés dans `tests_utilisateur/tests_utilisateurs.csv`.
- Les profils anonymisés sont conservés dans `tests_utilisateur/profils_utilisateurs.csv`.
- La synthèse est disponible dans `tests_utilisateur/rapport_tests_utilisateurs.md`.

---

## 6. Analyse attendue après les tests

Pour chaque participant, conserver :

| Mesure | Valeur attendue | Valeur observée | Écart / commentaire |
| :--- | :---: | :---: | :--- |
| Temps pour identifier le piège | < 2 min | P05 : 132 s ; P07 : 121 s | NO-GO sur identification rapide |
| Identification correcte du piège | $\ge 80\,\%$ | 75 % | NO-GO |
| Clarté perçue | $\ge 4/5$ | 3,75/5 | NO-GO |
| Neutralité perçue | $\ge 4/5$ | 4,13/5 | GO |

Le bilan final doit distinguer explicitement les hypothèses confirmées, les résultats négatifs, les limites d'échantillon et les modifications apportées à l'interface.
