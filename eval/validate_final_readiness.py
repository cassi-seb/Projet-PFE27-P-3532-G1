import csv
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "eval" / "rapport_arbitrage_test_final.md"
USER_CSV = ROOT / "docs" / "grille_tests_utilisateurs.csv"
CONSENT = ROOT / "docs" / "consentement_tests_utilisateurs.md"


def read_report():
    if not REPORT.exists():
        return None
    return REPORT.read_text(encoding="utf-8")


def technical_go(content):
    if not content:
        return False
    if "Verdict d'Arbitrage Global" not in content:
        return False
    return "**GO — Système Validé pour Déploiement**" in content


def p95_under_threshold(content):
    if not content:
        return False
    match = re.search(r"\*\*Porte 5\*\*.*?\*\*([0-9.,]+) ms\*\*", content)
    if not match:
        return False
    value = float(match.group(1).replace(",", ".").replace(" ", ""))
    return value < 8000


def count_real_user_results():
    if not USER_CSV.exists():
        return 0
    participants = set()
    valid_rows = 0
    with USER_CSV.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            pid = (row.get("participant_id") or "").strip()
            nature = (row.get("nature") or "").strip().lower()
            if nature in {"synthetique", "simule", "fictif", "fake"}:
                continue
            pid_ok = re.fullmatch(r"P\d{2}", pid) is not None
            measured = all(
                str(row.get(field) or "").strip()
                for field in ("temps_secondes", "piège_trouve", "identification_correcte", "clarté_1_a_5", "neutralite_1_a_5")
            )
            if pid_ok and measured:
                participants.add(pid)
                valid_rows += 1
    return len(participants)


def main():
    content = read_report()
    users = count_real_user_results()
    tech_go = technical_go(content)
    latency_go = p95_under_threshold(content)
    consent_ready = CONSENT.exists()
    ready = tech_go and latency_go and users >= 6 and consent_ready

    print("=" * 70)
    print("VALIDATION DE PRÉPARATION À LA SOUTENANCE FINALE")
    print("=" * 70)
    print(f"Rapport technique GO           : {'GO' if tech_go else 'NO-GO'}")
    print(f"Latence P95 sous 8000 ms       : {'GO' if latency_go else 'NO-GO'}")
    print(f"Participants réels mesurés     : {users}/6 minimum")
    print(f"Consentement documenté         : {'GO' if consent_ready else 'NO-GO'}")
    print(f"Verdict Excellent vérifiable   : {'GO' if ready else 'NO-GO'}")
    print("=" * 70)

    if not ready:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
