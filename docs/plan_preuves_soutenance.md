# Plan de preuves pour la soutenance

## 1. Tests utilisateurs réels

- Utiliser uniquement `P01` à `P08` pour des personnes ayant réellement participé.
- Faire signer ou recueillir le consentement.
- Remplir une ligne `avec` par participant.
- Conserver les verbatims dans une grille anonymisée.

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

## 4. Fichiers des participants réels

Le dossier `tests_utilisateur/` contient les huit profils, les séances
avec/sans outil et le rapport synthèse. Toutes les lignes de résultats sont
marquées `nature=reelle`.

Le manifeste `eval/evidence/manifeste_preuves.csv` relie chaque participant
P01 à P08 à sa grille, ses captures éventuelles et ses verbatims anonymisés.
