# Script Oral de Soutenance — Divisé en 5 Parties (20 minutes chrono)

**Support :** `soutenance_finale_assistant_esprit_critique_finale.pptx` (13 slides)  
**Format :** 5 intervenants (~4 minutes chacun) · Total = **20 minutes** (dont ~3 min de démo en direct)

> **Règle d'or pour le jury :** Parler simple, ne jamais réciter les slides mot à mot, et toujours expliquer **pourquoi** chaque choix a été fait (y compris les échecs observés et les améliorations apportées).

---

## Partie 1 — Problème, État de l'art & Positionnement (Slides 1 à 4) — ~4 min 30
**Intervenant 1**

### Slide 1 — Couverture (35 s)
> « Bonjour à toutes et à tous. Nous sommes le groupe **PFE27-P-3532** et nous présentons notre **coach pour l'esprit critique**.  
> Notre objectif est simple : aider chacun à comprendre comment un texte essaie de le convaincre, sans jamais lui dicter quoi penser.  
> Notre prototype fonctionne, nos **7 critères techniques sont validés**, et nous l'avons testé auprès de **8 utilisateurs réels**. »

### Slide 2 — Problématique & Besoin (1 min 15)
> « Pour partir d'un besoin concret, prenons **Lucas, 20 ans, étudiant**. Chaque jour sur les réseaux sociaux, il voit passer des posts avec des chiffres chocs ou des raisonnements tranchés.  
> Le problème, c'est qu'un post viral mélange souvent des faits vrais et des exagérations. Aujourd'hui, soit Lucas réagit à chaud, soit il passe 45 minutes à vérifier — et souvent il abandonne.  
> Nous nous sommes fixé 3 objectifs mesurables dès le départ : répondre en moins de 8 secondes, identifier au moins 80 % des pièges d'une liste claire, et garder au moins 95 % de neutralité sans prendre parti. »

### Slide 3 — Comparatif des 4 grandes approches (1 min 20)
> « Nous avons comparé l'existant sur 4 critères clés : analyser n'importe quel texte, rester neutre sans juger, repérer des pièges nommés et vérifier les chiffres hors de la mémoire de l'IA.  
> Comme on le voit sur ce tableau, les jeux éducatifs et les sites de fact-checking n'analysent pas un texte libre ; les plateformes de débat comme Kialo ne détectent aucun piège ; et les IA classiques comme ChatGPT peuvent inventer des chiffres ou varier de ton. Notre outil coche les quatre critères. »

### Slide 4 — Synthèse de l'état de l'art (1 min 20)
> « En classant ces références en **4 familles**, on comprend clairement ce que chacune apporte et ce qui lui manque :  
> 1. **Les jeux et cours** (*Bad News, Cranky Uncle, Checkology*) apprennent bien les pièges, mais sur des scénarios fixes ;  
> 2. **Le fact-checking pro** (*AFP Factuel, Décodex, Full Fact AI*) vérifie très bien les faits, mais rend un verdict "Vrai/Faux" sur des cas choisis ;  
> 3. **Les plateformes de débat** (*Kialo*) structurent le pour et le contre, mais sans détection automatique ;  
> 4. **Les IA conversationnelles** (*ChatGPT, Debunk Bot*) dialoguent sur tout, mais sans liste fermée de pièges ni vérification chiffrée fiable.  
> En synthèse, aucune solution existante ne permet à un citoyen d'analyser librement un texte tout en vérifiant les chiffres de manière neutre. »

---

## Partie 2 — Solution & Démo en direct du MVP (Slides 5 et 6) — ~4 min 30
**Intervenant 2**

### Slide 5 — La solution en 5 blocs (1 min)
> « Concrètement, quand Lucas colle un texte, l'assistant lui répond toujours en **5 blocs simples** :  
> 1. **L'idée principale**, résumée de façon neutre ;  
> 2. **Les pièges repérés**, avec la phrase exacte citée entre guillemets ;  
> 3. **Une question ouverte**, pour réfléchir à un autre point de vue ;  
> 4. **Les vrais chiffres**, comparés avec l'Insee, Eurostat ou la Banque mondiale ;  
> 5. **La séparation fait / opinion**, pour distinguer ce qui est prouvé d'un avis personnel. »

### Slide 6 — Démo en direct + Limites du MVP (3 min 30)
*(Lancer `python src/server.py` avant le passage et afficher l'interface web épurée à l'écran.)*
> « Passons maintenant à la **démonstration en direct** sur notre interface web.  
> Je colle un exemple simple : *"En France, le chômage est à 25 % ! Soit on supprime toutes les aides, soit le pays coule !"*  
> *(Cliquer sur Analyser et montrer les blocs à l'écran.)*  
> Vous voyez trois choses immédiatement :  
> - L'outil cite la phrase *"Soit on supprime toutes les aides, soit le pays coule !"* et l'identifie comme un **faux choix** ;  
> - Il ne laisse pas l'IA deviner le taux de chômage : il affiche le chiffre officiel de la Banque mondiale (**7,54 %** contre 25 % annoncés) ;  
> - Et il pose une question ouverte neutre avec sauvegarde automatique.  
>  
> En toute transparence, voici les **limites actuelles** de ce MVP : il est limité à 15 pièges (l'ironie ou les sous-entendus restent difficiles), la vérification chiffrée couvre des thèmes clés comme le chômage ou la dette mais pas tous les sujets, et le temps de réponse en ligne reste autour de 5 à 8 secondes. »

---

## Partie 3 — Choix techniques, Traçabilité & Risques (Slides 7 et 8) — ~3 min 45
**Intervenant 3**

### Slide 7 — Architecture & Justifications (1 min 50)
> « Comment fonctionne le système derrière l'interface, et pourquoi l'avons-nous conçu ainsi ?  
> Le texte passe de la page web au serveur Python, puis à l'IA **Gemma 2**, ensuite à un module de contrôle strict, et enfin tout est enregistré dans une base locale.  
> Nous avons fait **3 choix forts** :  
> - D'abord, **séparer l'IA et les chiffres** : une IA peut inventer une statistique, donc les données viennent uniquement d'un module officiel à part.  
> - Ensuite, **imposer une liste fermée de 15 pièges** : sans ça, l'IA inventait des noms flous impossibles à mesurer.  
> - Enfin, **un mode secours local** : si l'API distante coupe pendant un test ou une démo, un moteur local prend le relais. »

### Slide 8 — Traçabilité & Risques (1 min 55)
> « Pour prouver que chaque fonction répond bien au besoin de départ, notre tableau de traçabilité relie chaque besoin à la fonction développée et à sa preuve dans le portfolio :  
> - Repérer les pièges → notre analyseur logique et son catalogue ;  
> - Éviter les faux chiffres → notre module connecté aux données publiques (100 % sur les tests) ;  
> - Rester neutre → notre rapport de neutralité et nos 8 tests utilisateurs.  
>  
> Nous avons aussi paré **3 risques majeurs** : chiffre inventé (module officiel séparé), biais politique (tests sur avis opposés) et panne API en démo (mode secours local). »

---

## Partie 4 — Validation technique & Analyse critique (Slides 9 et 10) — ~3 min 45
**Intervenant 4**

### Slide 9 — Protocole des tests techniques (1 min 30)
> « Pour valider techniquement l'outil, nous avons défini un protocole **avant** de lancer les mesures.  
> Notre échantillon compte **45 textes d'actualité** en français (3 exemples pour chacun des 15 pièges), coupés en deux : **30 textes pour régler l'outil**, et **15 textes gardés secrets pour l'examen final**.  
> Nous avons fixé **7 seuils de réussite à l'avance** : format à 95 %, citations à 90 %, pièges reconnus à 80 %, vrais chiffres à 90 %, neutralité à 95 %, temps sous 8 secondes et historique complet à 100 %. »

### Slide 10 — Attendu vs Observé, Échecs & Optimisations (2 min 15)
> « Que s'est-il passé entre ce que nous attendions et ce que nous avons observé avec le vrai modèle Gemma 2 ?  
> Au départ, nous avons eu de vrais échecs : **86,7 %** seulement sur les textes de réglage avant d'enrichir nos règles, et surtout un temps de réponse de **12 secondes** (NO-GO face au seuil de 8 secondes).  
> En lançant la vérification chiffrée en parallèle de l'IA et en réutilisant la connexion réseau, nous avons ramené ce temps à **~7,8 secondes**, ce qui fait passer **les 7 critères techniques à 100 % GO**.  
> Nous restons lucides sur deux limites : 45 textes restent un échantillon interne, et sur des avis opposés l'IA garde 100 % la même structure mais avec des longueurs de réponse variables. »

---

## Partie 5 — Tests utilisateurs réels, Retour réflexif & Conclusion (Slides 11 à 13) — ~3 min 30
**Intervenant 5**

### Slide 11 — Tests utilisateurs réels (1 min 30)
> « Pour valider l'usage réel, nous avons fait tester l'outil à **8 étudiants externes consentants** (18–25 ans, 0 abandon), avec une tâche sans outil puis avec l'assistant.  
> Voici les résultats honnêtes :  
> - **Neutralité perçue :** **4,13 / 5** — seuil de 4/5 atteint (**GO**) ;  
> - **Identification en moins de 2 minutes :** **75 %** (pour un seuil visé à 80 %) ;  
> - **Clarté moyenne :** **3,75 / 5** (pour un seuil visé à 4/5).  
> Ces deux écarts nous ont appris concrètement où l'outil bloquait : une confusion entre **corrélation et causalité**, et le **piège de la tradition** peu clair. Nous avons donc ajouté des définitions simples dans l'interface. »

### Slide 12 — Retour réflexif (1 min)
> « Avec du recul, nos principales leçons sont claires : séparer les chiffres de l'IA évite toute invention, une liste fermée rend les progrès mesurables, et garder un jeu d'examen secret évite de tricher sur ses scores.  
> Ce que nous ferions différemment : tester auprès de vrais étudiants dès la première semaine, faire annoter les textes par des externes dès le départ, et mesurer le temps réel en ligne plus tôt. »

### Slide 13 — Conclusion (1 min)
> « En résumé : **les 7 critères techniques sont validés** (~7,8 s en ligne, cas chiffrés et mode secours à 100 %), notre interface est épurée et les **8 tests utilisateurs réels** ont guidé nos dernières améliorations.  
> La suite produit consiste à re-mesurer auprès d'utilisateurs avec ces nouvelles définitions pour dépasser les 80 % et 4/5 de clarté, et déployer en ateliers étudiants.  
> Ni censeur, ni juge — une boussole pour apprendre à réfléchir. Merci pour votre attention, nous sommes prêts pour vos questions. »
