import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from src.assistant import query_assistant
from src.fact_checker import verify_factual_claims


CASES = [
    {
        "id": "FACT-CHOMAGE",
        "text": "Le chômage atteint 25 % en France et menace toute l'économie.",
        "expected": "comparaison_disponible",
    },
    {
        "id": "FACT-HORS-PERIMETRE",
        "text": "Cette réforme coûtera exactement 17 milliards d'euros aux ménages.",
        "expected": "hors_indicateurs_macro",
    },
    {
        "id": "FACT-SANS-CHIFFRE",
        "text": "Cette loi est injuste pour les familles et doit être revue.",
        "expected": "sans_chiffre",
    },
]


def run():
    rows = []
    for case in CASES:
        start = time.time()
        fact = verify_factual_claims(case["text"])
        fact_status = fact[0].get("type_verification") if fact else "aucun"
        fact_ms = (time.time() - start) * 1000

        fact_ok = fact_status == case["expected"]
        rows.append({
            "id": case["id"],
            "fact_status": fact_status,
            "attendu": case["expected"],
            "fact_ok": fact_ok,
            "fact_ms": round(fact_ms, 2),
        })

    old_key = os.environ.pop("OPENROUTER_API_KEY", None)
    try:
        start = time.time()
        resp, valid, latency, raw = query_assistant(
            "Le chiffre de chômage annoncé à 25 % doit-il être vérifié.",
            provider="simulation",
        )
        local_ms = (time.time() - start) * 1000
    finally:
        if old_key:
            os.environ["OPENROUTER_API_KEY"] = old_key

    local_ok = resp is not None and valid
    report = {
        "cases_factuels": rows,
        "mode_secours": {
            "valide": local_ok,
            "latence_ms": round(local_ms, 2),
            "provider_force": "simulation",
        },
    }

    report_path = ROOT / "eval" / "rapport_cas_operationnels.md"
    report_path.write_text(
        "# Rapport des cas opérationnels\n\n"
        "## Cas factuels\n\n"
        "| Cas | Statut obtenu | Statut attendu | Résultat | Temps |\n"
        "| :--- | :--- | :--- | :---: | :---: |\n"
        + "\n".join(
            f"| {r['id']} | {r['fact_status']} | {r['attendu']} | "
            f"{'GO' if r['fact_ok'] else 'NO-GO'} | {r['fact_ms']:.2f} ms |"
            for r in rows
        )
        + "\n\n## Mode secours\n\n"
        f"- **Sortie locale valide :** {'GO' if local_ok else 'NO-GO'}\n"
        f"- **Latence locale :** {local_ms:.2f} ms\n"
        f"- **Mode forcé :** simulation\n",
        encoding="utf-8",
    )

    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(report_path)


if __name__ == "__main__":
    run()
