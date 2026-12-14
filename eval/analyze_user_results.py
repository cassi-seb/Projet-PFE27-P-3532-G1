import csv
import re
import sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "docs" / "grille_tests_utilisateurs.csv"
REPORT_PATH = ROOT / "eval" / "rapport_tests_utilisateurs_reels.md"

PLACEHOLDERS = {"", "a_remplir"}


def clean(value):
    return str(value or "").strip()


def main():
    if not CSV_PATH.exists():
        raise SystemExit("Grille utilisateur introuvable.")

    participants = {}
    invalid_rows = []

    with CSV_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {
            "participant_id", "age", "date", "avec_sans_outil",
            "temps_secondes", "piège_attendu", "piège_trouve",
            "identification_correcte", "clarté_1_a_5",
            "neutralite_1_a_5", "abandon", "verbatim",
            "amelioration_souhaitee",
        }
        missing_columns = required.difference(reader.fieldnames or [])
        if missing_columns:
            raise SystemExit(f"Colonnes manquantes : {sorted(missing_columns)}")

        for line_number, row in enumerate(reader, start=2):
            nature = clean(row.get("nature")).lower()
            if nature not in {"reelle", "réelle", "real"}:
                invalid_rows.append((line_number, "nature doit être réelle"))
                continue

            pid = clean(row.get("participant_id"))
            mode = clean(row.get("avec_sans_outil")).lower()
            if not re.fullmatch(r"P\d{2}", pid):
                if pid.lower() not in PLACEHOLDERS:
                    invalid_rows.append((line_number, "participant_id"))
                continue

            participants.setdefault(pid, {})[mode] = row

    complete = {}
    for pid, modes in participants.items():
        if "avec" not in modes:
            invalid_rows.append((pid, "ligne 'avec' absente"))
            continue

        row = modes["avec"]
        values = {key: clean(row.get(key)).lower() for key in (
            "temps_secondes", "piège_attendu", "piège_trouve",
            "identification_correcte", "clarté_1_a_5",
            "neutralite_1_a_5", "abandon",
        )}
        if any(value in PLACEHOLDERS for value in values.values()):
            invalid_rows.append((pid, "valeur de mesure manquante"))
            continue

        try:
            temps = float(clean(row["temps_secondes"]).replace(",", "."))
            clarte = int(clean(row["clarté_1_a_5"]))
            neutralite = int(clean(row["neutralite_1_a_5"]))
        except ValueError:
            invalid_rows.append((pid, "format numérique invalide"))
            continue

        correct = clean(row["identification_correcte"]).lower() in {"oui", "true", "1", "yes"}
        complete[pid] = {
            "temps": temps,
            "correct": correct,
            "clarte": clarte,
            "neutralite": neutralite,
            "abandon": clean(row["abandon"]).lower() in {"oui", "true", "1", "yes"},
            "verbatim": clean(row["verbatim"]),
            "amelioration": clean(row["amelioration_souhaitee"]),
        }

    count = len(complete)
    if count < 6:
        REPORT_PATH.write_text(
            "# Rapport des tests utilisateurs réels\n\n"
            "**Statut : INCOMPLET**\n\n"
            f"Participants complets : {count}/6 minimum.\n\n"
            "Les données concernent uniquement les passations réelles recensées.\n",
            encoding="utf-8",
        )
        print(f"Tests utilisateurs incomplets : {count}/6 participants.")
        print("Rapport enregistré sans conclure à une réussite.")
        raise SystemExit(1)

    success = sum(item["correct"] for item in complete.values())
    under_two_minutes = sum(
        item["temps"] < 120 and item["correct"] for item in complete.values()
    )
    success_rate = under_two_minutes / count * 100
    mean_clarte = sum(item["clarte"] for item in complete.values()) / count
    mean_neutralite = sum(item["neutralite"] for item in complete.values()) / count
    abandon_count = sum(item["abandon"] for item in complete.values())

    mean_neutralite_display = Decimal(str(mean_neutralite)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    report = f"""# Rapport des tests utilisateurs réels

**Statut :** {'VALIDÉ' if success_rate >= 80 and mean_clarte >= 4 and mean_neutralite >= 4 else 'PARTIEL / ÉCHEC'}  
**Participants complets :** {count}

| Indicateur | Mesure réelle | Seuil | Statut |
| :--- | :---: | :---: | :---: |
| Identification correcte en moins de 2 minutes | {success_rate:.1f}% | >= 80% | {'GO' if success_rate >= 80 else 'NO-GO'} |
| Identification correcte globale | {success / count * 100:.1f}% | Informatif | {'GO' if success == count else 'À examiner'} |
| Clarté moyenne | {mean_clarte:.2f}/5 | >= 4/5 | {'GO' if mean_clarte >= 4 else 'NO-GO'} |
| Neutralité moyenne | {mean_neutralite_display}/5 | >= 4/5 | {'GO' if mean_neutralite >= 4 else 'NO-GO'} |
| Abandons | {abandon_count} | À expliquer | {'À risque' if abandon_count else 'Aucun'} |

## Résultats individuels

"""
    for pid, item in complete.items():
        report += (
            f"- **{pid}** : temps {item['temps']:.0f} s ; "
            f"piège {'correct' if item['correct'] else 'incorrect'} ; "
            f"clarté {item['clarte']}/5 ; neutralité {item['neutralite']}/5.\n"
        )
        if item["verbatim"]:
            report += f"  - Verbatim anonymisé : « {item['verbatim']} »\n"
        if item["amelioration"]:
            report += f"  - Amélioration proposée : « {item['amelioration']} »\n"

    if invalid_rows:
        report += "\n## Lignes à revoir\n\n"
        for pid, reason in invalid_rows:
            report += f"- {pid} : {reason}\n"

    REPORT_PATH.write_text(report, encoding="utf-8")
    print(REPORT_PATH)


if __name__ == "__main__":
    main()
