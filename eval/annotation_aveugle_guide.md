# Guide d'annotation à l'aveugle — Pièges d'argumentation (F001–F015)

**Projet :** PFE27-P-3532 — Assistant pédagogique d'esprit critique  
**Date :** 14/12/2026  
**Annotateurs :** Suzy Cassandra Ebobisse + Bryan Tachi Yemelong  
**Protocole :** Double annotation INDÉPENDANTE — ne vous concertez pas avant d'avoir rempli chacun votre colonne

---

## Protocole

1. Ouvrez `eval/annotation_aveugle_grille.csv` dans Excel ou LibreOffice Calc
2. Lisez chaque texte dans la colonne `Texte`
3. **Suzy** remplit uniquement la colonne `Code_Suzy` (ex : F007)
4. **Bryan** remplit uniquement la colonne `Code_Bryan` (ex : F007)
5. La colonne `Note_Suzy` / `Note_Bryan` est facultative — expliquez votre choix si vous hésitez
6. Si vous voyez **plusieurs pièges**, mettez le principal (le plus évident), ou notez les deux séparés par `+` (ex : `F007+F009`)
7. Si vous ne voyez **aucun piège clair**, mettez `AUCUN`
8. **Ne regardez pas la réponse de l'autre avant d'avoir fini vos 20 annotations**

---

## Les 15 codes de pièges d'argumentation

| Code | Nom | Description courte | Exemple |
|------|-----|--------------------|---------|
| **F001** | Ad hominem | Attaque la personne plutôt que l'argument | *"Il est trop jeune pour comprendre la politique"* |
| **F002** | Appel à l'autorité | Cite une autorité sans preuve vérifiable | *"Les experts le disent tous"* (sans source) |
| **F003** | Appel à l'émotion | Vise à susciter peur/pitié pour convaincre | *"Pensez aux enfants !"* |
| **F004** | Appel à la nature | Ce qui est naturel est forcément bon | *"Ce remède est 100% naturel donc sans danger"* |
| **F005** | Appel à la tradition | On l'a toujours fait ainsi donc c'est juste | *"Cette loi existe depuis 100 ans, ne la changeons pas"* |
| **F006** | Argument circulaire | La conclusion est déjà dans la prémisse | *"La Bible est vraie car Dieu dit qu'elle est vraie"* |
| **F007** | Faux dilemme | Présente seulement 2 options alors qu'il en existe d'autres | *"Soit tu es avec nous, soit tu es contre nous"* |
| **F008** | Généralisation hâtive | Tire une règle générale d'un seul cas | *"Mon voisin a fumé et vécu 90 ans, donc fumer ne tue pas"* |
| **F009** | Pente glissante | Enchaîne des conséquences catastrophiques sans preuve | *"Si on autorise ça, bientôt tout sera permis"* |
| **F010** | Homme de paille | Déforme la position adverse pour mieux l'attaquer | *"Les écolos veulent qu'on revienne à l'âge de pierre"* |
| **F011** | Tu quoque | Répond à une critique par une autre critique | *"Tu me critiques mais toi tu fais pareil !"* |
| **F012** | Appel à la popularité | C'est vrai car beaucoup le croient | *"80% des gens pensent que… donc c'est vrai"* |
| **F013** | Appel à la peur | Exagère une menace pour paralyser la réflexion | *"Si on ne fait rien, c'est la fin de la civilisation"* |
| **F014** | Fausse causalité | Confond corrélation et relation cause-effet | *"Le taux de crime a baissé après l'élection du maire, c'est grâce à lui"* |
| **F015** | Hareng rouge (diversion) | Introduit un sujet hors-sujet pour éviter la vraie question | *"Vous critiquez notre bilan, mais regardez ce qu'a fait l'opposition !"* |

---

## Après l'annotation

Une fois les deux colonnes remplies, lancez :

```bash
python eval/calcul_kappa.py
```

Le script calculera automatiquement le Cohen's Kappa et affichera les désaccords.

**Seuil cible : Kappa ≥ 0,75** (accord substantiel selon l'échelle de Landis & Koch)
