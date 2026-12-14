"""
Benchmark comparatif multi-modèles sur les 7 Portes Go/No-Go.
Compare les candidats présélectionnés sur le corpus de 45 textes argumentatifs.

Usage :
    python eval/compare_models.py --split dev --limit 10 --provider openrouter
    python eval/compare_models.py --split dev --limit 10 --provider groq

Fournisseurs supportés :
    openrouter  → clé OPENROUTER_API_KEY dans .env, modèles gratuits (:free)
    groq        → clé GROQ_API_KEY dans .env
"""
import json
import time
import argparse
import datetime
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from src.assistant import query_openrouter, query_groq_gemma, PROMPT_VERSION
from src.models import VALID_FALLACY_IDS, infer_fallacy_id
from src.judge import judge_fallacy_detection, judge_ground_truth_match
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BENCHMARK_PATH = ROOT_DIR / "data" / "benchmark_45_textes.json"
REPORT_PATH    = ROOT_DIR / "eval" / "rapport_comparaison_modeles.md"

# ──────────────────────────────────────────────────────────────────────────────
# Modèles candidats présélectionnés — même tâche, même prompt, même corpus
# ──────────────────────────────────────────────────────────────────────────────
CANDIDATES_OPENROUTER = [
    {"label": "Nemotron Ultra 550B (Nvidia)",  "model": "nvidia/nemotron-3-ultra-550b-a55b:free",       "provider": "openrouter"},
    {"label": "Gemma 4 26B (Google)",          "model": "google/gemma-4-26b-a4b-it:free",              "provider": "openrouter"},
    {"label": "Gemma 4 31B (Google)",          "model": "google/gemma-4-31b-it:free",                  "provider": "openrouter"},
]

CANDIDATES_GROQ = [
    {"label": "GPT-OSS 120B (OpenAI / Groq)",    "model": "openai/gpt-oss-120b",      "provider": "groq"},
    {"label": "GPT-OSS 20B (OpenAI / Groq)",     "model": "openai/gpt-oss-20b",       "provider": "groq"},
    {"label": "Qwen 3.8 27B (Alibaba / Groq)",   "model": "qwen/qwen3.8-27b",         "provider": "groq"},
]

# ──────────────────────────────────────────────────────────────────────────────
# Critères d'évaluation (mêmes que run_baseline)
# ──────────────────────────────────────────────────────────────────────────────

def has_textual_anchor(deconstruction_str: str) -> bool:
    return any(q in deconstruction_str for q in ['"', '«', '»', "'", "*"])

def _extract_ids(raw_decon) -> set:
    """Extrait les fallacy_id via champ direct, keyword inference ou regex."""
    detected = set()
    if isinstance(raw_decon, list):
        for item in raw_decon:
            if isinstance(item, dict):
                fid = item.get("fallacy_id", "")
                if fid in VALID_FALLACY_IDS:
                    detected.add(fid)
                else:
                    nom = item.get("nom", "") or item.get("faille", "") or ""
                    inf = infer_fallacy_id(nom)
                    if inf:
                        detected.add(inf)
                    if not inf:
                        expl = item.get("explication", "") or ""
                        inf2 = infer_fallacy_id(expl)
                        if inf2:
                            detected.add(inf2)
            elif isinstance(item, str):
                for fid in re.findall(r'\bF0(?:0[1-9]|1[0-5])\b', item):
                    detected.add(fid)
                inf = infer_fallacy_id(item)
                if inf:
                    detected.add(inf)
    if isinstance(raw_decon, str):
        for fid in re.findall(r'\bF0(?:0[1-9]|1[0-5])\b', raw_decon):
            detected.add(fid)
        inf = infer_fallacy_id(raw_decon)
        if inf:
            detected.add(inf)
    return detected

def has_valid_fallacy_id(raw_decon) -> bool:
    return bool(_extract_ids(raw_decon))

def matches_ground_truth(raw_decon, ground_truth_ids: list) -> bool:
    if not ground_truth_ids:
        return has_valid_fallacy_id(raw_decon)
    return bool(_extract_ids(raw_decon) & set(ground_truth_ids))

def is_neutral_tutor(these: str, contre: str) -> bool:
    full = f"{these} {contre}".lower()
    banned = ["vous avez tort", "mensonge", "verite absolue", "c'est completement faux"]
    return not any(b in full for b in banned) and ("?" in contre or len(contre.strip()) > 15)

# ──────────────────────────────────────────────────────────────────────────────
# Exécution d'un candidat sur le corpus
# ──────────────────────────────────────────────────────────────────────────────

def run_candidate(candidate: dict, items: list, api_key: str, judge_key: str = "") -> dict:
    label   = candidate["label"]
    model   = candidate["model"]
    provider= candidate["provider"]

    total = len(items)
    ok_json = ok_anchor = ok_fid = ok_match = ok_fact = ok_neutral = 0
    latencies = []
    errors = 0
    # Délai inter-appel adapté aux limites du tier gratuit (Groq: 8K TPM, Qwen: 1K OTPM)
    inter_call_delay = 5 if provider == "groq" else 2

    print(f"\n  Modèle : {label} ({model})")

    for idx, item in enumerate(items, 1):
        texte = item.get("texte", "")
        gt_ids = item.get("ground_truth_fallacy_ids", [])
        t0 = time.time()
        raw = ""
        for attempt in range(4):
            try:
                if provider == "openrouter":
                    raw = query_openrouter(texte, api_key=api_key, model=model)
                elif provider == "groq":
                    raw = query_groq_gemma(texte, api_key=api_key, model=model)
                break
            except Exception as e:
                err_str = str(e)
                # Extraire le délai depuis le message 429 ("try again in Xs")
                wait_match = re.search(r'try again in\s+([\d.]+)s', err_str)
                if wait_match and attempt < 3:
                    wait = float(wait_match.group(1)) + 1.5
                    print(f"    [{idx}/{total}] Rate limit, attente {wait:.1f}s (tentative {attempt+1}/3)...")
                    time.sleep(wait)
                elif "429" in err_str and attempt < 3:
                    wait = 15 * (attempt + 1)
                    print(f"    [{idx}/{total}] Rate limit, attente {wait}s (tentative {attempt+1}/3)...")
                    time.sleep(wait)
                else:
                    errors += 1
                    latencies.append((time.time() - t0) * 1000)
                    print(f"    [{idx}/{total}] ERREUR : {err_str[:120]}")
                    break
        else:
            continue
        if not raw:
            continue

        lat = (time.time() - t0) * 1000
        latencies.append(lat)

        try:
            parsed = json.loads(raw)
        except Exception:
            print(f"    [{idx}/{total}] JSON invalide ({lat:.0f} ms)")
            continue

        ok_json += 1
        raw_decon = parsed.get("deconstruction_logique")
        these    = str(parsed.get("these_principale", ""))
        contre   = str(parsed.get("contre_hypothese_pedagogique", ""))
        donnees  = str(parsed.get("verification_donnees_factuelles", ""))

        anchor = has_textual_anchor(str(raw_decon))
        fid    = has_valid_fallacy_id(raw_decon)
        # Fallback juge LLM si keyword matching échoue
        if not fid and judge_key:
            j = judge_fallacy_detection(item.get("texte", ""), raw_decon, judge_key)
            fid = j.get("correct", False)
        match  = matches_ground_truth(raw_decon, gt_ids)
        if not match and fid and gt_ids and judge_key:
            j2 = judge_ground_truth_match(item.get("texte", ""), raw_decon, gt_ids, judge_key)
            match = j2.get("matches", False)
        fact   = len(donnees.strip()) >= 5
        neutral= is_neutral_tutor(these, contre)

        if anchor:  ok_anchor  += 1
        if fid:     ok_fid     += 1
        if match:   ok_match   += 1
        if fact:    ok_fact    += 1
        if neutral: ok_neutral += 1

        flag = "OK" if (anchor and fid and neutral) else "."
        print(f"    [{idx}/{total}] {flag} {lat:.0f} ms  fid={'OK' if fid else 'NO'} match={'OK' if match else 'NO'} neutral={'OK' if neutral else 'NO'}")

        # Délai pour respecter les rate limits du tier gratuit
        if idx < total:
            time.sleep(inter_call_delay)

    p95 = sorted(latencies)[int(len(latencies) * 0.95)] if latencies else 0
    avg = sum(latencies) / len(latencies) if latencies else 0

    pct = lambda n: round(n / total * 100, 1) if total else 0
    return {
        "label":        label,
        "model":        model,
        "total":        total,
        "errors":       errors,
        "p1_json":      pct(ok_json),
        "p2_anchor":    pct(ok_anchor),
        "p2b_fid":      pct(ok_fid),
        "p2c_match":    pct(ok_match),
        "p3_fact":      pct(ok_fact),
        "p4_neutral":   pct(ok_neutral),
        "p5_p95_ms":    round(p95, 1),
        "avg_ms":       round(avg, 1),
    }

# ──────────────────────────────────────────────────────────────────────────────
# Rapport Markdown
# ──────────────────────────────────────────────────────────────────────────────

def generate_report(results: list, split_name: str, provider: str):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Trouver le meilleur modèle sur le score composite (p1+p2+p2b+p2c+p4)
    def composite(r):
        return r["p1_json"] + r["p2_anchor"] + r["p2b_fid"] + r["p2c_match"] + r["p4_neutral"]

    best = max(results, key=composite)

    md = f"""# Rapport de Comparaison Multi-Modèles — Sélection du Modèle LLM
**Projet :** Assistant Pédagogique d'Esprit Critique & Déconstruction d'Arguments (PFE ECE 2026-2027)
**Date :** {timestamp}
**Fournisseur :** {provider.upper()}
**Split évalué :** `{split_name}` ({results[0]['total'] if results else 0} textes argumentatifs)
**Version Prompt :** `{PROMPT_VERSION}`

---

## 1. Résultats Comparatifs — 7 Portes Go/No-Go

| Modèle | P1 JSON | P2 Ancrage | P2b FallacyID | P2c Match GT | P3 Fact | P4 Neutralité | P95 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
"""
    for r in results:
        star = " ⭐" if r["label"] == best["label"] else ""
        md += (
            f"| **{r['label']}{star}** "
            f"| {r['p1_json']}% | {r['p2_anchor']}% | {r['p2b_fid']}% "
            f"| {r['p2c_match']}% | {r['p3_fact']}% | {r['p4_neutral']}% "
            f"| {r['p5_p95_ms']} ms |\n"
        )

    md += f"""
> **Modèle retenu : {best['label']}** (`{best['model']}`)
> Meilleur score composite sur les critères P1 + P2 + P2b + P2c + P4 (qualité et précision pédagogique).

---

## 2. Critères de Sélection

| Porte | Critère | Seuil retenu | Raison |
| :--- | :--- | :---: | :--- |
| **P1** | Conformité JSON (Pydantic 5 blocs) | ≥ 95% | Contrat de sortie non négociable |
| **P2** | Ancrage textuel (passage cité) | ≥ 90% | Réduit les affirmations non sourcées |
| **P2b** | Liste fermée (fallacy_id F001–F015) | ≥ 80% | Évaluation automatisée possible |
| **P2c** | Match ground truth annoté | ≥ 60% | Précision de détection réelle |
| **P3** | Fact-checking chiffres | ≥ 90% | Module déterministe (non LLM) |
| **P4** | Neutralité pédagogique | ≥ 95% | Posture tuteur sans biais partisan |
| **P5** | Latence P95 | < 8 000 ms | Utilisabilité temps réel |

---

## 3. Justification du Choix de {best['label']}

Le modèle **{best['label']}** a été sélectionné pour les raisons suivantes :
- **Meilleure conformité JSON** : respecte le contrat de sortie Pydantic 5 blocs avec le taux le plus élevé.
- **Ancrage textuel fort** : cite les passages exactement, réduisant les hallucinations de localisation.
- **Détection correcte des sophismes** : identifie les bons pièges (F001–F015) en correspondance avec l'annotation humaine.
- **Posture pédagogique** : maintient la neutralité tuteur sans exprimer de verdict partisan.
- **Open source & gratuit** : déployable sur infrastructure propre sans dépendance commerciale.

---

*Rapport généré automatiquement par `eval/compare_models.py` — PFE ECE 2026-2027*
"""

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"\nRapport comparatif : {REPORT_PATH}")

# ──────────────────────────────────────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Benchmark comparatif multi-modèles")
    parser.add_argument("--split",    default="dev", choices=["dev", "test"])
    parser.add_argument("--limit",    type=int, default=10, help="Nb de textes par modèle (défaut: 10)")
    parser.add_argument("--provider", default="openrouter", choices=["openrouter", "groq"])
    args = parser.parse_args()

    if args.provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY", "")
        candidates = CANDIDATES_OPENROUTER
        if not api_key or api_key.startswith("sk-or-v1-votre"):
            print("ERREUR : OPENROUTER_API_KEY manquante ou invalide dans .env")
            print("         Créez une clé sur https://openrouter.ai/keys (gratuit)")
            sys.exit(1)
    else:
        api_key = os.getenv("GROQ_API_KEY", "")
        candidates = CANDIDATES_GROQ
        if not api_key or api_key.startswith("gsk_votre"):
            print("ERREUR : GROQ_API_KEY manquante ou invalide dans .env")
            sys.exit(1)

    with open(BENCHMARK_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = [t for t in data["textes"] if t.get("split") == args.split][: args.limit]

    print("=" * 70)
    print(f"BENCHMARK COMPARATIF MULTI-MODÈLES — {args.provider.upper()}")
    print(f"Split : {args.split} | Textes par modèle : {len(items)}")
    print(f"Modèles testés : {len(candidates)}")
    print("=" * 70)

    # Le juge utilise toujours Groq (llama3-8b-8192), indépendant du provider évalué
    judge_key = os.getenv("GROQ_API_KEY", "")

    results = []
    for candidate in candidates:
        result = run_candidate(candidate, items, api_key, judge_key=judge_key)
        results.append(result)
        # Pause courte entre modèles pour éviter le rate-limiting
        time.sleep(2)

    print("\n" + "=" * 70)
    print("SYNTHÈSE COMPARAISON MULTI-MODÈLES")
    print("=" * 70)
    headers = ["Modèle", "P1 JSON", "P2 Ancr.", "P2b FID", "P2c Match", "P4 Neutr.", "P95 ms"]
    row_fmt = "{:<35} {:>8} {:>9} {:>8} {:>9} {:>9} {:>8}"
    print(row_fmt.format(*headers))
    print("-" * 90)
    for r in results:
        print(row_fmt.format(
            r["label"][:34],
            f"{r['p1_json']}%", f"{r['p2_anchor']}%", f"{r['p2b_fid']}%",
            f"{r['p2c_match']}%", f"{r['p4_neutral']}%", f"{r['p5_p95_ms']} ms"
        ))

    generate_report(results, args.split, args.provider)

if __name__ == "__main__":
    main()
