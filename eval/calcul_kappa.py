"""
Calcul de l'accord inter-annotateurs (Cohen's Kappa) pour la double annotation à l'aveugle.
Usage : python eval/calcul_kappa.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FALLACY_CODES = {
    "F001": "Ad hominem (attaque de la personne)",
    "F002": "Appel à l'autorité",
    "F003": "Appel à l'émotion",
    "F004": "Appel à la nature",
    "F005": "Appel à la tradition",
    "F006": "Argument circulaire (pétition de principe)",
    "F007": "Faux dilemme (fausse dichotomie)",
    "F008": "Généralisation hâtive",
    "F009": "Pente glissante",
    "F010": "Homme de paille (strawman)",
    "F011": "Tu quoque (et toi alors ?)",
    "F012": "Appel à la popularité",
    "F013": "Appel à la peur",
    "F014": "Fausse causalité (cum hoc / post hoc)",
    "F015": "Hareng rouge (diversion)",
}

VALID_CODES = set(FALLACY_CODES.keys())


def normalize(code: str) -> str:
    code = code.strip().upper()
    if code and not code.startswith("F"):
        code = "F" + code
    if code in VALID_CODES:
        return code
    return "INCONNU"


def cohen_kappa(labels_a, labels_b):
    assert len(labels_a) == len(labels_b)
    n = len(labels_a)
    all_codes = sorted(VALID_CODES | {"INCONNU"})

    # Observed agreement
    agree = sum(a == b for a, b in zip(labels_a, labels_b))
    p_o = agree / n

    # Expected agreement
    freq_a = {c: labels_a.count(c) / n for c in all_codes}
    freq_b = {c: labels_b.count(c) / n for c in all_codes}
    p_e = sum(freq_a.get(c, 0) * freq_b.get(c, 0) for c in all_codes)

    if p_e == 1.0:
        return 1.0
    kappa = (p_o - p_e) / (1 - p_e)
    return kappa


def main():
    grille_path = ROOT / "eval" / "annotation_aveugle_grille.csv"
    if not grille_path.exists():
        print(f"Fichier introuvable : {grille_path}")
        sys.exit(1)

    rows = []
    with open(grille_path, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    labels_suzy = [normalize(r.get("Code_Suzy", "")) for r in rows]
    labels_bryan = [normalize(r.get("Code_Bryan", "")) for r in rows]

    missing_suzy = sum(1 for l in labels_suzy if l == "INCONNU")
    missing_bryan = sum(1 for l in labels_bryan if l == "INCONNU")

    if missing_suzy + missing_bryan > 0:
        print(f"\nATTENTION : {missing_suzy} codes manquants/invalides (Suzy), {missing_bryan} (Bryan)")
        for i, r in enumerate(rows):
            if normalize(r.get("Code_Suzy","")) == "INCONNU" or normalize(r.get("Code_Bryan","")) == "INCONNU":
                print(f"  Ligne {i+1} [{r['ID']}]: Suzy='{r.get('Code_Suzy','')}' Bryan='{r.get('Code_Bryan','')}'")

    kappa = cohen_kappa(labels_suzy, labels_bryan)
    agree_count = sum(a == b for a, b in zip(labels_suzy, labels_bryan))

    print("\n" + "="*60)
    print("RÉSULTATS — ACCORD INTER-ANNOTATEURS")
    print("="*60)
    print(f"Textes annotés     : {len(rows)}")
    print(f"Accords            : {agree_count}/{len(rows)} ({100*agree_count/len(rows):.1f}%)")
    print(f"Cohen's Kappa      : {kappa:.3f}")
    print()
    if kappa >= 0.75:
        print("✓ KAPPA VALIDÉ (≥ 0.75) — Corpus fiable pour l'évaluation")
    elif kappa >= 0.60:
        print("⚠ Kappa acceptable (0.60-0.75) — Revoir les cas divergents")
    else:
        print("✗ Kappa insuffisant (< 0.60) — Discussion et révision du guide nécessaires")

    print("\nDétail des désaccords :")
    for i, (r, a, b) in enumerate(zip(rows, labels_suzy, labels_bryan)):
        if a != b:
            print(f"  [{r['ID']}] Suzy={a} vs Bryan={b} | {r['Texte'][:60]}...")

    # Save result
    result_path = ROOT / "eval" / "kappa_resultat.txt"
    with open(result_path, "w", encoding="utf-8") as f:
        f.write(f"Date : 2026-12-14\n")
        f.write(f"Annotateurs : Suzy Cassandra Ebobisse + Bryan Tachi Yemelong\n")
        f.write(f"Textes annotés : {len(rows)}\n")
        f.write(f"Accords : {agree_count}/{len(rows)}\n")
        f.write(f"Cohen's Kappa : {kappa:.3f}\n")
        f.write(f"Seuil cible : >= 0.75\n")
        f.write(f"Verdict : {'VALIDÉ' if kappa >= 0.75 else 'NON VALIDÉ'}\n")
    print(f"\nRésultat sauvegardé : {result_path}")


if __name__ == "__main__":
    main()
