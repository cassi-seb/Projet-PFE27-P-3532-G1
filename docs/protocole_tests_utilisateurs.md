# Protocole de Tests Utilisateurs (À réaliser avant la soutenance finale)

**Statut actuel :** **À FAIRE** (aucun test utilisateur réel n'a encore été réalisé ; aucune donnée simulée n'est utilisée).  
**Objectif :** Vérifier sur des personnes correspondant à la cible et extérieures à l'équipe que l'assistant aide réellement à repérer les pièges d'un texte sans orienter l'opinion.

---

## 1. Hypothèse à vérifier
> *Un étudiant (18–25 ans) repère plus vite et plus justement le piège argumentatif d'un post viral lorsqu'il utilise notre assistant que lorsqu'il lit le texte seul, tout en percevant l'outil comme neutre.*

---

## 2. Participants recrutés
- **Nombre :** 6 à 8 participants extérieurs à l'équipe PFE.
- **Profil cible :** Étudiants (18–25 ans) exposés régulièrement aux réseaux sociaux / actualités en ligne (profil « Lucas »), sans formation avancée en rhétorique.

---

## 3. Scénario de passation (10 minutes par participant)
1. **Mise en situation (1 min) :** Présentation neutre de l'outil sans influencer le participant.
2. **Tâche A — Sans outil (3 min) :** Le participant lit un post argumentatif court et note quel piège ou problème il repère.
3. **Tâche B — Avec l'assistant (4 min) :** Le participant colle un second post équivalent dans l'interface web (`src/server.py`), lit les 5 blocs et répond à 3 questions courtes :
   - Quel est le piège principal identifié ?
   - Les explications des 5 blocs sont-elles claires (note de 1 à 5) ?
   - L'outil vous semble-t-il neutre et non-jugeant (note de 1 à 5) ?
4. **Débriefing libre (2 min) :** Points confus, améliorations souhaitées.

---

## 4. Critères de succès définis à l'avance
- **Compréhension / efficacité :** $\ge 80\,\%$ des participants identifient le piège principal en moins de 2 minutes avec l'outil.
- **Clarté perçue :** Note moyenne de clarté des 5 blocs $\ge 4 / 5$.
- **Neutralité perçue :** Note moyenne de neutralité $\ge 4 / 5$.

---

## 5. Calendrier réaliste & Preuves à conserver dans le portfolio
- **Semaine 1 :** Finalisation de la grille d'observation et recrutement des 6 à 8 participants.
- **Semaine 2 :** Passation des sessions (en présentiel ou visio) et archivage des notes anonymisées + captures d'écran dans `eval/`.
- **Semaine 3 :** Synthèse des résultats réels (réussites, échecs, écarts attendu/observé) et intégration dans le support de soutenance finale.
