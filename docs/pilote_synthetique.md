# Pilote synthétique — ce qu'il permet et ce qu'il ne permet pas

## Utilisation autorisée

Le pilote synthétique sert à :

- vérifier que les scripts de calcul fonctionnent ;
- tester les seuils avant la collecte ;
- préparer la mise en forme des tableaux ;
- entrainer l'équipe à expliquer les écarts ;
- détecter une erreur dans le protocole.

Lancer le pilote :

```powershell
python eval/simulate_user_pilot.py
```

## Interdiction de présentation

Les fichiers générés ne peuvent pas être utilisés comme :

- preuve de tests utilisateurs humains ;
- justification d'un échantillon réel ;
- mesure de clarté perçue ;
- mesure de neutralité perçue ;
- mesure de satisfaction des étudiants.

Ils doivent rester étiquetés `nature = synthetique`.

## Résultat d'évaluation

Le script `eval/validate_final_readiness.py` continue d'exiger les participants
réels dans `docs/grille_tests_utilisateurs.csv`. Les fichiers synthétiques ne
sont jamais comptés dans son verdict.
