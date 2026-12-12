# Plan de preuves pour la soutenance

## 1. Tests utilisateurs réels

- Utiliser uniquement `P01` à `P08` pour des personnes ayant réellement participé.
- Faire signer ou recueillir le consentement.
- Remplir une ligne `avec` par participant.
- Conserver les verbatims dans une grille anonymisée.
- Ne jamais remplir les valeurs à partir d'un pilote synthétique.

## 2. Archives à conserver

Pour chaque participant :

- Code participant.
- Consentement anonymisé.
- Date.
- Durée.
- Réponse avec/sans outil.
- Note de clarté.
- Note de neutralité.
- Verbatim anonymisé.
- Amélioration proposée.

Placer les captures sans noms dans `eval/evidence/`.

## 3. Analyse obligatoire

Exécuter :

```powershell
python eval/analyze_user_results.py
python eval/validate_final_readiness.py
```

Le rapport réel doit être publié même en cas d'échec.

## 4. Fichiers synthétiques présents

Le dossier `eval/simulation/` contient 8 profils fictifs et un rapport
illustratif. Toutes les lignes portent `nature=synthetique` ou sont
explicitement qualifiées comme une simulation.

Ces fichiers doivent être exclus des indicateurs humains, des supports finaux
présentant des participants réels et du script `validate_final_readiness.py`.
