# Script Oral de Soutenance — Divisé en 5 Parties (20 minutes chrono)

**Support :** `soutenance_finale_assistant_esprit_critique.pptx` (13 slides)  
**Format :** 5 intervenants (~4 minutes chacun) · Total = **20 minutes** (dont ~3 min de démo en direct)

> **Règle d'or pour le jury :** Parler simple, ne jamais réciter des slides mot à mot, et toujours dire **pourquoi** on a fait chaque choix (sans cacher les limites ni les tests utilisateurs qui restent à mener).

---

## Partie 1 — Problème, État de l'art & Positionnement (Slides 1 à 4) — ~4 min 30
**Intervenant 1**

### Slide 1 — Couverture (40 s)
> « Bonjour à toutes et à tous. Nous sommes l'équipe **PFE27-P-3532** et nous présentons notre **coach pour l'esprit critique**.  
> Notre idée est simple : aider chacun à repérer les pièges d'un texte, sans jamais lui dicter quoi penser.  
> Aujourd'hui, notre MVP fonctionne, nous l'avons évalué techniquement sur 45 textes, et nous allons vous montrer ce qui marche, ses limites, et les tests utilisateurs qu'il nous reste à mener avant la soutenance finale. »

### Slide 2 — Problématique & Besoin (1 min 15)
> « Pour partir d'un besoin concret, prenons **Lucas, 20 ans, étudiant**. Chaque jour sur les réseaux sociaux, il voit passer des posts avec des chiffres chocs ou des raisonnements tranchés.  
> Le problème, c'est qu'un post viral mélange souvent des faits vrais et des exagérations. Aujourd'hui, soit Lucas réagit à chaud selon son avis, soit il passe 45 minutes à vérifier — et souvent il abandonne.  
> Nous nous sommes fixé 3 objectifs mesurables dès le départ : répondre en moins de 8 secondes, identifier au moins 80 % des pièges d'une liste claire, et garder au moins 95 % de neutralité sans prendre parti. »

### Slide 3 — Comparatif des 4 grandes approches (1 min 20)
> « Nous avons comparé l'existant sur 4 critères clés : analyser n'importe quel texte, rester neutre sans juger, repérer des pièges nommés et vérifier les chiffres hors de la mémoire de l'IA.  
> Comme on le voit sur ce tableau, les jeux éducatifs et les sites de fact-checking n'analysent pas un texte libre ; les plateformes de débat comme Kialo ne détectent aucun piège ; et les IA classiques comme ChatGPT peuvent inventer des chiffres ou varier de ton. Notre outil coche les quatre critères. »

### Slide 4 — Synthèse de l'état de l'art (1 min 15)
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
*(Lancer `python src/server.py` avant le passage et afficher l'interface web à l'écran.)*
> « Passons maintenant à la **démonstration en direct** sur notre interface web.  
> Je colle un exemple simple : *"En France, le chômage est à 25 % ! Soit on supprime toutes les aides, soit le pays coule !"*  
> *(Cliquer sur Analyser et montrer les blocs à l'écran.)*  
> Vous voyez trois choses immédiatement :  
> - L'outil cite la phrase *"Soit on supprime toutes les aides, soit le pays coule !"* et l'identifie comme un **faux choix** (code F006) ;  
> - Il ne laisse pas l'IA deviner le taux de chômage : il affiche le chiffre officiel de la Banque mondiale (**7,54 %** contre 25 % annoncés) ;  
> - Et il pose une question ouverte neutre avec sauvegarde automatique.  
>  
> En toute transparence, voici les **limites actuelles** de ce MVP : il est limité à 15 pièges (l'ironie ou les sous-entendus restent difficiles), la vérification chiffrée couvre des thèmes clés comme le chômage ou la dette mais pas tous les sujets, et il n'a pas encore été testé par des étudiants externes. »

---

## Partie 3 — Choix techniques, Traçabilité & Risques (Slides 7 et 8) — ~4 min
**Intervenant 3**

### Slide 7 — Architecture & Justifications (2 min)
> « Comment fonctionne le système derrière l'interface, et pourquoi l'avons-nous conçu ainsi ?  
> Le texte passe de la page web au serveur Python, puis à l'IA **Gemma 2**, ensuite à un module de contrôle strict, et enfin tout est enregistré dans une base locale SQLite.  
> Nous avons fait **3 choix forts** :  
> - D'abord, **séparer l'IA et les chiffres** : une IA peut inventer une statistique, donc les données viennent uniquement d'un module Python relié aux sources officielles.  
> - Ensuite, **imposer une liste fermée de 15 pièges (F001 à F015)** : sans ça, l'IA inventait des noms flous impossibles à évaluer.  
> - Enfin, **un mode secours local** : si l'API distante coupe pendant un test ou une démo, un moteur local prend le relais pour garantir la continuité. »

### Slide 8 — Traçabilité & Risques (2 min)
> « Pour prouver que chaque fonction répond bien au besoin de départ, voici notre tableau de traçabilité, avec les fichiers exacts dans notre portfolio :  
> - Repérer les pièges → `src/assistant.py` et `src/bias_matcher.py` ;  
> - Éviter les faux chiffres → `src/fact_checker.py` (100 % sur la Porte 3) ;  
> - Rester neutre → vérifié dans `eval/rapport_neutralite_miroirs.md`.  
>  
> Nous avons aussi identifié **3 risques majeurs** et leurs parades : le risque de chiffre inventé (paré par l'API séparée), le risque de biais politique (contrôlé par des paires gauche/droite) et le risque de panne API en démo (paré par le mode secours). »

---

## Partie 4 — Validation technique & Analyse critique (Slides 9 et 10) — ~3 min 45
**Intervenant 4**

### Slide 9 — Protocole des tests techniques (1 min 30)
> « Pour valider techniquement l'outil avant les tests humains, nous avons défini un protocole **avant** de lancer les mesures.  
> Notre échantillon compte **45 textes d'actualité** en français (3 exemples pour chacun des 15 pièges). Nous les avons coupés en deux : **30 textes de réglage** pour améliorer nos règles, et **15 textes gardés secrets** pour l'examen final.  
> Nous avons fixé **7 seuils de réussite à l'avance** : format à 95 %, citations à 90 %, liste F001–F015 à 80 %, vrais chiffres à 90 %, neutralité à 95 %, temps sous 8 secondes et sauvegarde à 100 %. Toutes les preuves sont dans `eval/` et la base SQLite. »

### Slide 10 — Attendu vs Observé, Échecs & Limites (2 min 15)
> « Que s'est-il passé quand nous avons comparé ce que nous attendions à ce que nous avons réellement observé ?  
> Sur les **15 textes d'examen**, les 7 critères sont passés à **100 %**, avec une symétrie de **100 %** sur 6 paires d'opinions opposées (écart de ton moyen de 7,8 points, sous le seuil de 15).  
> Mais tout n'a pas réussi du premier coup : sur les **30 textes de réglage**, le repérage F001–F015 n'était qu'à **86,7 %** (4 échecs comme `DEV-18`), car certaines formulations n'étaient pas prévues dans nos mots-clés.  
> Et nous restons lucides sur **3 limites** : le temps mesuré (1 996 ms au P95) inclut l'API de chiffres mais le texte reste en mode local sans clé LLM distante, 45 textes restent un petit échantillon écrit par l'équipe, et surtout les vrais retours humains manquent encore. »

---

## Partie 5 — Tests utilisateurs à mener, Retour réflexif & Conclusion (Slides 11 à 13) — ~3 min 15
**Intervenant 5**

### Slide 11 — Protocole de tests utilisateurs à réaliser (1 min 15)
> « Nous le disons très clairement : **les tests utilisateurs avec de vraies personnes restent à faire** avant la soutenance finale, et aucune donnée n'a été simulée.  
> Voici le protocole précis que nous allons exécuter :  
> - **Hypothèse** : un étudiant repère mieux le piège d'un post avec l'assistant qu'en lisant seul ;  
> - **Participants** : 6 à 8 étudiants de 18 à 25 ans extérieurs à l'équipe ;  
> - **Scénario (10 min)** : lire 2 posts (un sans outil, un avec), puis répondre à 3 questions ;  
> - **Critères de succès** : au moins 80 % trouvent le piège en moins de 2 minutes, et donnent une note de clarté et de neutralité d'au moins 4 sur 5 ;  
> - **Calendrier** : Semaine 1 recrutement, Semaine 2 passation et captures dans le portfolio, Semaine 3 analyse finale. »

### Slide 12 — Retour réflexif (1 min 15)
> « Avec du recul, qu'avons-nous appris ?  
> Qu'il ne faut jamais laisser une IA réciter des chiffres, qu'une liste fermée de 15 pièges est indispensable pour mesurer des progrès, et que séparer les jeux de réglage et d'examen évite de se tromper sur ses propres scores.  
> Ce que nous ferions différemment : tester auprès de vrais étudiants dès la première semaine au lieu d'attendre que la technique soit prête, et faire relire nos 45 textes par des personnes externes dès le départ. »

### Slide 13 — Conclusion (45 s)
> « En résumé : notre prototype est fonctionnel, évalué techniquement sur 7 critères et prêt pour les tests terrain.  
> D'ici la soutenance finale, notre priorité est de mener ces 6 à 8 tests utilisateurs, de mesurer la latence réelle avec l'API en ligne et d'ajouter tous les retours au portfolio.  
> Notre ambition reste la même : ni censeur, ni juge — une boussole pour apprendre à réfléchir. Merci pour votre attention, nous sommes prêts pour vos questions. »
