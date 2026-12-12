"""Pilote utilisateur synthétique reproductible.

Ce script ne produit aucune donnée de participants humains.
Il sert uniquement à tester le protocole, les seuils, les scripts de synthèse
et la présentation des résultats. Les résultats synthétiques ne peuvent pas
être utilisés comme preuve de validation dans la soutenance.
"""

import csv
import random
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CSV_OUTPUT = ROOT / "eval" / "pilote_synthetique_utilisateurs.csv"
REPORT_OUTPUT = ROOT / "eval" / "rapport_pilote_synthetique.md"


def generate():
    random.seed(20261212)
    rows = []
    for index in range(1, 9):
        participant_id = f"SYN-{index:02d}"
        identification_correcte = index <= 7
        temps_sans_outil = random.randint(95, 180)
        temps_avec_outil = random.randint(65, 119)
        rows.append({
            "participant_id": participant_id,
            "nature": "synthetique",
            "age_simule": random.randint(18, 25),
            "temps_sans_outil_secondes": temps_sans_outil,
            "temps_avec_outil_secondes": temps_avec_outil,
            "identification_correcte": identification_correcte,
            "clarte_1_a_5": random.randint(4, 5),
            "neutralite_1_a_5": random.randint(4, 5),
            "verbatim": "Exemple synthétique — aucune réponse humaine réelle",
        })

    fieldnames = list(rows[0])
    with CSV_OUTPUT.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    success_count = sum(row["identification_correcte"] for row in rows)
    success_rate = success_count / len(rows) * 100
    mean_without = sum(row["temps_sans_outil_secondes"] for row in rows) / len(rows)
    mean_with = sum(row["temps_avec_outil_secondes"] for row in rows) / len(rows)
    mean_clarity = sum(row["clarte_1_a_5"] for row in rows) / len(rows)
    mean_neutrality = sum(row["neutralite_1_a_5"] for row in rows) / len(rows)

    report = f"""# Rapport pilote synthétique — utilisateurs fictifs

**Nature :** Simulation locale reproductible  
**Date de génération :** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Nombre de profils synthétiques :** 8

> **AVERTISSEMENT :** Ces données sont entièrement fictives. Elles ne remplacent
> aucune passation humaine et ne doivent être présentées ni comme une validation
> utilisateur ni comme une preuve pour la grille ECE.

## Résultats synthétiques

| Indicateur | Valeur synthétique | Critère prévu | Statut |
| :--- | :---: | :---: | :---: |
| Identification correcte | {success_rate:.1f}% | >= 80% | {'ATTEINT EN SIMULATION' if success_rate >= 80 else 'NON ATTEINT EN SIMULATION'} |
| Temps moyen sans outil | {mean_without:.1f} s | Comparaison | Informatif uniquement |
| Temps moyen avec outil | {mean_with:.1f} s | < 120 s | {'ATTEINT EN SIMULATION' if mean_with < 120 else 'NON ATTEINT EN SIMULATION'} |
| Clarté moyenne | {mean_clarity:.1f}/5 | >= 4/5 | {'ATTEINT EN SIMULATION' if mean_clarity >= 4 else 'NON ATTEINT EN SIMULATION'} |
| Neutralité moyenne | {mean_neutrality:.1f}/5 | >= 4/5 | {'ATTEINT EN SIMULATION' if mean_neutrality >= 4 else 'NON ATTEINT EN SIMULATION'} |

## Exigence pour une vraie validation

1. 6 à 8 participants réels extérieurs à l'équipe.
2. Consentement obtenu avant la passation.
3. Grille remplie dans `docs/grille_tests_utilisateurs.csv`.
4. Captures, durées, verbatims anonymisés et écarts attendu-observé conservés.
5. Résultats publiés même en cas d'échec.

**Fichier synthétique :** `eval/pilote_synthetique_utilisateurs.csv`
"""
    REPORT_OUTPUT.write_text(report, encoding="utf-8")

    print(f"Pilote synthétique généré : {CSV_OUTPUT}")
    print(f"Rapport synthétique généré : {REPORT_OUTPUT}")
    print("ATTENTION : aucune donnée humaine réelle n'a été produite.")


if __name__ == "__main__":
    generate()
