# Guide de Préparation au Jury & Protocoles de Tests — PFE27-P-3532

Ce document rassemble tout ce que tu dois **maîtriser pour les 20 minutes de Questions-Réponses** face au jury ECE, basé sur la **grille d'évaluation finale**, ton **support PDF (19 slides)** et les **tests réels du dépôt**.

---

## 1. Points d'attention repérés dans ton PPT (à corriger ou anticiper)

Le jury lit très vite les incohérences sur les slides. Voici les **5 points exacts** repérés dans ton PDF :

1. **Slide 14 (`9/RESULTATS`) — Contradiction titre vs tableau :**  
   Le titre dit **« 7/7 seuils atteints »**, mais la ligne *Contrôle statistique* affiche **`75% NO-GO`** en rouge.  
   *À faire :* Soit corriger le titre en **« 6/7 seuils atteints (1 limite assumée) »**, soit expliquer clairement pourquoi ce seuil est à 75 % (voir §3).
2. **Slide 17 (`12/PERSPECRIVES`) — Typo + copier-coller de la Slide 16 :**  
   - Coquille dans le titre : `PERSPECRIVES` au lieu de `PERSPECTIVES`.  
   - Les puces de la Slide 17 (*« Séparer les chiffres officiels... »*, *« Tester auprès de vrais étudiants... »*) sont **identiques** à celles de la Slide 16 (*Retour réflexif*).  
   - La Slide 16 affiche aussi le numéro de page `17` en bas.
3. **Slide 11 (`6/NOTRE SOLUTION`) — Modèle affiché (`Gemma 2 / Groq`) vs code actuel :**  
   Le code actuel (`src/assistant.py` v2.5.0) utilise par défaut `openai/gpt-oss-120b` sur Groq et `nvidia/nemotron-3-ultra-550b-a55b:free` sur OpenRouter (et `src/judge.py` utilise `openai/gpt-oss-20b`).  
   *Comment répondre si le jury demande :* Expliquer que le prototype a démarré sur **Gemma 2**, puis que l'architecture modulaire a permis de tester et comparer plusieurs modèles ouverts (voir `eval/compare_models.py`) pour améliorer le respect du format JSON.
4. **Slide 18 & 19 — Ordre et logo :**  
   - Le logo affiche `ALAX` (le `F` de *FALAX* est coupé/invisible sur fond noir).  
   - La slide *« Merci de nous avoir écouté ! »* (page 18) est placée **avant** *« PLACE A LA DEMO »* (page 19).
5. **Règle d'or du mail ECE :**  
   **« Ne présentez pas à l'oral ce qui n'est pas dans votre portfolio. »** Vérifie que le modèle économique (Slide 9) et les chiffres du $\kappa$ de Cohen (Slide 13) figurent bien dans ton dossier/portfolio déposé.

---

## 2. Les deux protocoles de tests à savoir réexpliquer clairement

Le jury (15 % de la note sur *Validation & résultats*) vérifie que **le protocole et les seuils ont été définis AVANT de lancer les tests**, et que vous savez expliquer **l'objectif, les conditions, les résultats et les limites**.

### A. Protocole des tests techniques (automatisés)
1. **Objectif :** Vérifier de façon automatique et répétable que l'assistant respecte le format à 5 blocs, cite le texte, identifie un piège dans une liste fermée, reste neutre, répond vite et trace tout.
2. **Corpus & séparation (Slide 13) :**
   - **45 textes argumentatifs en français** couvrant les **15 familles de pièges (`F001–F015`)** (3 textes par piège).
   - **30 textes (`dev`)** utilisés pour ajuster les règles et le prompt.
   - **15 textes (`test`)** gardés **intacts / protégés** pour l'évaluation finale, sans ajustement dessus.
3. **Validation de l'annotation en aveugle (`eval/calcul_kappa.py`) :**
   - Pour éviter que l'équipe ne s'auto-valide sur ses propres textes, **20 textes** ont été annotés en aveugle (`eval/annotation_aveugle_grille.xlsx`).
   - **Résultat :** $\kappa$ de Cohen = **0,55** (accord modéré, classique sur des textes rhétoriques ambigus) et **80 % d'accord partiel**.
4. **Les 7 seuils fixés à l'avance (Portes Go / No-Go dans `eval/run_baseline.py`) :**
   - **Porte 1 (Format JSON Pydantic) :** $\ge 95\,\%$ → empêcher l'interface de planter.
   - **Porte 2 (Ancrage textuel) :** $\ge 90\,\%$ → passage exact cité entre guillemets.
   - **Porte 2b (Liste fermée `F001–F015`) :** $\ge 80\,\%$ → au moins un identifiant valide.
   - **Porte 3 (Contrôle statistique) :** $\ge 90\,\%$ → comparaison sur les indicateurs couverts (chômage, inflation, PIB, dette, population).
   - **Porte 4 (Neutralité & question) :** $\ge 95\,\%$ → zéro verdict partisan + présence d'une question ouverte.
   - **Porte 5 (Latence P95) :** $< 8\,000\text{ ms}$ (8 s) → temps max acceptable pour 95 % des requêtes.
   - **Porte 6 (Traçabilité SQLite) :** $= 100\,\%$ → chaque appel est enregistré avec horodatage et latence.
5. **Tests complémentaires :**
   - **Cas opérationnels (`eval/test_operational_cases.py`) :** vérifie 3 situations clés (*indicateur connu*, *chiffre hors périmètre*, *texte sans chiffre*) + le *mode secours local*.
   - **Neutralité miroirs (`eval/test_neutrality_mirrors.py`) :** compare **6 paires de textes opposés** (gauche vs droite) pour vérifier l'absence de parti pris.

### B. Protocole des tests utilisateurs réels (humains)
1. **Objectif & hypothèse :** Vérifier auprès de **personnes externes à l'équipe** (correspondant au persona Lucas) si l'assistant aide à identifier le piège d'un post en moins de 2 minutes tout en restant clair et perçu comme neutre.
2. **Participants & éthique :**
   - **8 étudiants consentants (18–25 ans)**, **extérieurs à l'équipe projet** (pas de camarades du groupe ni de proches).
   - Consentement documenté, données anonymisées (`P01` à `P08`).
3. **Déroulement d'une session (~10 min par participant) :**
   - **Tâche A (sans outil) :** lire un premier post argumentatif et identifier le problème seul (temps moyen mesuré : **132 s**).
   - **Tâche B (avec l'assistant) :** analyser un second post équivalent dans l'interface web et répondre à 3 questions (piège principal, note de clarté /5, note de neutralité /5 ; temps moyen mesuré : **109 s**, soit **−17 %**, 7/8 plus rapides).
   - **Débriefing :** recueil des blocages et suggestions.
4. **Critères de succès fixés à l'avance vs Résultats réels (Slide 15) :**
   - **Identification correcte en $< 2$ min :** seuil $\ge 80\,\%$ → observé **75 % (6/8)** (**NO-GO**).
   - **Clarté moyenne :** seuil $\ge 4/5$ → observé **3,75 / 5** (**NO-GO**).
   - **Neutralité perçue :** seuil $\ge 4/5$ → observé **4,13 / 5** (**GO**).
   - **Abandons :** **0 / 8**.

---

## 3. Questions difficiles probables du jury (et comment répondre)

### Question 1 : *« Sur vos tests utilisateurs, vous êtes NO-GO à 75 % et 3,75/5. Votre outil ne marche donc pas ? »*
- **Bonne réponse :** « Au contraire, ces tests ont rempli leur rôle. La neutralité est validée (`4,13/5`), 7 participants sur 8 ont été plus rapides (`109 s` contre `132 s`), et les 2 échecs (`P05` sur *corrélation vs causalité* et `P07` sur *l'appel à la tradition*) nous ont montré exactement où le vocabulaire bloquait. Nous avons ajouté des définitions courtes et des exemples concrets dans l'interface pour corriger ce point. »

### Question 2 : *« Pourquoi votre contrôle statistique est-il à 75 % (NO-GO) sur la Slide 14 ? Et comment gérez-vous un chiffre hors économie ? »*
- **Bonne réponse :** « Notre module déterministe (`src/fact_checker.py`) couvre volontairement un périmètre borné d'indicateurs nationaux officiels (Banque mondiale / Insee : chômage, inflation, PIB, dette, population). Lorsqu'un texte cite un chiffre hors de ces séries (ex. une étude sur les écrans ou un montant isolé), l'outil ne compare rien au hasard : il le signale comme **hors indicateurs suivis**, donne 3 critères de vérification (source, date, échantillon) et propose des liens vers l'Insee et Google Fact Check. »

### Question 3 : *« Vos 45 textes ont été écrits par vous-mêmes. Comment prouver qu'il n'y a pas de biais ? »*
- **Bonne réponse :** « Nous assumons cette limite de taille (45 textes). Pour limiter notre propre biais, nous avons (1) séparé strictement **30 textes de développement** et **15 textes d'examen** jamais utilisés pour ajuster les règles, et (2) fait relire **20 textes en aveugle** ce qui donne un $\kappa$ de Cohen de **0,55** (accord modéré, montrant justement que certains textes contiennent plusieurs lectures possibles). »

### Question 4 : *« Comment avez-vous fait passer la latence sous les 8 secondes (7,76 s) ? »*
- **Bonne réponse :** « Au départ, le système dépassait `11–12 s` car la vérification chiffrée attendait la fin de l'appel au modèle de langage. Nous avons parallélisé la vérification chiffrée (`ThreadPoolExecutor`) et réutilisé la session HTTP, ce qui a ramené le P95 à **`7,76 s`**, sous notre seuil de 8 s. »

### Question 5 : *« Qu'en est-il du risque cybersécurité / RGPD mentionné sur la Slide 12 ? »*
- **Bonne réponse :** « Nous avons identifié deux points de vigilance lors de l'audit interne (`docs/audit-securite-yassir.md`) : (1) le journal SQLite conservait un extrait de la saisie utilisateur (à anonymiser/minimiser en production) et (2) côté tableau de bord enseignant (`prof.html`), les statistiques individuelles sont masquées s'il y a moins de 5 étudiants sur un code promo pour éviter la ré-identification. Par ailleurs, la validation Pydantic rejette toute réponse JSON incomplète. »
*(Note technique à corriger avant mise en production : dans `src/assistant.py` et `src/judge.py`, `verify=False` désactive la vérification du certificat SSL — si le jury pose la question, expliquez qu'il faut le réactiver en production).*

### Question 6 : *« Pourquoi ne pas juste demander à ChatGPT ? »*
- **Bonne réponse (Slide 8) :** « Une IA généraliste dialogue librement, mais son format change, son ton varie selon la question et elle peut inventer des chiffres. Ici, on impose **5 blocs fixes**, une **liste fermée de 15 pièges** avec citation exacte, et **des chiffres séparés** qui ne viennent jamais de la mémoire du modèle. »

### Question 7 : *« Votre modèle économique (Slide 9 : 5 €/étudiant/an, AWS) est-il réaliste ? »*
- **Bonne réponse :** « C'est une projection de coûts pour montrer la viabilité en établissement scolaire : à ~`0,0003 €` par analyse, 10 000 élèves représentent ~`125–265 €/mois` d'infrastructure. Le modèle B2B établissements (5 €/an/élève) permet de couvrir ces coûts avec un palier gratuit enseignant pour faciliter l'adoption en ateliers. »

---

## 4. Réflexes d'attitude pour maximiser les 4 % « Interaction et réactivité »
1. **Reformule la question** avant de répondre : *« Si je comprends bien votre question, vous vous demandez si... »*
2. **Distingue ce que tu sais de ce que tu supposes :** si un chiffre n'a pas été testé, dis franchement *« Nous ne l'avons pas encore mesuré, voici comment nous le testerions »*.
3. **Ne récite pas les slides :** appuie-toi sur les visuels pour expliquer **pourquoi** vous avez pris chaque décision.
