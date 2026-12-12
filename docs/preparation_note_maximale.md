# Dossier de préparation — niveau Excellent

**Projet :** Assistant pédagogique d'esprit critique  
**État :** prototype démontrable, mais validation finale incomplète  
**Principe :** aucune donnée positive ne doit être présentée avant d'avoir été mesurée.

---

## 1. Matrice besoin → fonction → preuve

| Besoin initial | Fonction du système | Preuve actuelle | Preuve finale attendue |
| :--- | :--- | :--- | :--- |
| Comprendre rapidement un texte | Interface web et décomposition en 5 blocs | Démo locale | Temps utilisateur moyen + retour de clarté |
| Nommer les pièges argumentatifs | Catalogue F001–F015 et citation exacte | `src/bias_matcher.py`, benchmark | Résultats test humains + 15 textes de test |
| Vérifier les chiffres | Sources déterministes Banque mondiale / Insee | `src/fact_checker.py`, Porte 3 | Rejeu reproductible des 15 textes |
| Éviter les opinions partisanes | Prompt neutre + paires miroirs | Rapport de neutralité | Résultats reproduits sur le modèle final |
| Conserver une preuve vérifiable | Journalisation SQLite | `logs_interactions.db` | Rapport horodaté et export des logs |
| Maintenir une démonstration disponible | Mode secours local | Simulation locale | Test réel API + test hors ligne documenté |

---

## 2. Résultats réels à conserver avant la soutenance

### Tests techniques

- Relancer les 15 textes protégés avec le fournisseur et le modèle réellement utilisés en soutenance.
- Obtenir P95 strictement inférieur à 8 000 ms.
- Conserver les sorties brutes, les versions de prompt, les modèles, les horaires et les journaux.
- Vérifier chaque porte avec le même script et publier GO / NO-GO global.

### Tests utilisateurs réalisés

- 8 participants réels externes à l'équipe, âgés de 18 à 25 ans.
- Consentement recueilli avant les passations.
- Tâche sans assistant puis tâche équivalente avec assistant.
- Résultat : 75 % d'identification correcte en moins de 2 minutes.
- Clarté : 3,75/5.
- Neutralité : 4,13/5.
- Résultats individuels anonymisés dans `tests_utilisateur/`.

---

## 3. Gestion des risques

| Risque | Indicateur | Mitigation | Preuve attendue |
| :--- | :--- | :--- | :--- |
| Hallucination chiffrée | Valeur absente ou différente d'une série officielle | Module déterministe séparé | Cas positif et cas hors périmètre |
| Biais partisan | Écart entre textes miroirs | Prompt contraignant + test de symétrie | Rapport neutre reproductible |
| Faux positif de piège | Piège non justifié par une citation | Liste fermée + citation exacte | Résultats du split test |
| Panne API | Échec fournisseur distant | Mode secours local | Test sans clé API |
| Confidentialité | Texte utilisateur transmis à un fournisseur | Prévenir l'utilisateur, aucun compte obligatoire | Politique d'usage et confidentialité |
| Disponibilité | Indisponibilité du site ou du fournisseur | Mode local, supervision et redémarrage | Fiche d'exploitation |
| Mauvaise compréhension | Baisse de note de clarté | Reformulation des blocs et test humain | Notes avant/après |

---

## 4. Rétrospective chiffrée

- Comparer les objectifs fixés aux mesures obtenues.
- Documenter les écarts comme des écarts, sans les masquer.
- Indiquer les décisions prises après un échec : correction du catalogue, amélioration des citations, parallélisation du fact-checking, réduction de la latence.
- Conserver les données négatives : pannes API, erreurs initiales, faux positifs, latence au-dessus du seuil.

### Résultats humains réels du 12 décembre 2026

- Participants complets : 8.
- Identification correcte en moins de 2 minutes : 75 %, seuil 80 %.
- Clarté moyenne : 3,75/5, seuil 4/5.
- Neutralité moyenne : 4,13/5, seuil 4/5.
- Abandons : 0.
- Écarts importants : P05 confond corrélation et causalité ; P07 ne nomme pas clairement l'appel à la tradition.

### Décisions prises après les résultats

- Ajouter une définition simple au pied de chaque piège concerné.
- Donner une question explicite pour distinguer succession, causalité et facteur commun sur F014.
- Donner une question de vérification sur l'efficacité actuelle pour F005.
- Simplifier les termes techniques de F005 et F014 dans l'interface.
- Conserver les verbatims anonymisés et les mesures négatives dans les preuves finales.

---

## 5. Roadmap priorisée

### Court terme

1. Obtenir P95 < 8 s avec le modèle final.
2. Repasser les 15 textes de test.
3. Exploiter les 8 tests utilisateurs déjà réalisés.
4. Finaliser la matrice besoins → fonctions → preuves.

### Moyen terme

1. Élargir les sources statistiques à davantage de séries officielles.
2. Faire relire le corpus par plusieurs annotateurs externes.
3. Mesurer l'accord inter-annotateurs.
4. Ajouter des cas hors périmètre pour éviter les réponses abusives.

### Long terme

1. Remplacer SQLite local par PostgreSQL dans un déploiement partagé.
2. Ajouter observabilité, gestion des secrets, rate limiting et consentement explicite.
3. Évaluer un modèle auto-hébergé, un cache sémantique et des budgets GPU.
4. Préparer un déploiement institutionnel avec partenaires de l'éducation aux médias.

---

## 6. État vérifiable actuel

| Élément | Etat |
| :--- | :--- |
| Format, ancrage, liste F001–F015, fact-checking et neutralité | Mesures disponibles mais à rejouer sur le modèle final |
| Latence P95 | NO-GO sur les dernières mesures |
| Traçabilité SQLite | GO sur les derniers rapports |
| Tests utilisateurs réels | 8 participants ; 75 % identification NO-GO, 3,75/5 clarté NO-GO, 4,13/5 neutralité GO |
| Matrice besoin-fonction-preuve | Complétée avec preuves disponibles et cellules humaines restantes |
| Risques et roadmap | Documentés ; jalons à mettre à jour après les vraies mesures |
| Fichiers `tests_utilisateur/` | Réels selon confirmation ; résultats à archiver avec consentement |

Le niveau « Excellent » n'est pas revendiqué tant que P95, les tests humains
réels et les preuves archivées ne sont pas tous conformes.

---

## 7. Questions finales du jury à préparer

1. **Pourquoi ce seuil ?**  
   Répondre par l'impact utilisateur, pas seulement par l'arbitraire : format pour l'affichage, citations pour la traçabilité, latence pour l'adoption.

2. **Pourquoi 45 textes ?**  
   Expliquer que l'échantillon mesure une baseline limitée et que les tests externes humains sont nécessaires pour valider l'utilité réelle.

3. **Que se passe-t-il hors périmètre ?**  
   Le système indique qu'une donnée n'est pas vérifiable automatiquement au lieu de l'inventer.

4. **Pourquoi pas simplement ChatGPT ?**  
   La différence vient du catalogue fermé, du fait séparé du jugement, du contrôle Pydantic, de la traçabilité et du test de neutralité.

5. **Que feriez-vous après une panne ou une dérive ?**  
   Décrire mode secours, journalisation, seuils d'alerte, mise en quarantaine des sorties invalides et recalibration.
