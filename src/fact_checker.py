"""
Module de vérification déterministe des données chiffrées (Fact-Checking Statistique Ouvert).
Conforme à l'Objectif O5 du PFE :
- 100% des valeurs de référence proviennent d'organismes officiels (Banque Mondiale, Insee, Eurostat).
- Explications claires, simples et accessibles au grand public.
"""

import re
import json
import urllib.request
from typing import Dict, Any, List, Optional

# Catalogue d'indicateurs macro-économiques (API Banque Mondiale V2 - Accès ouvert sans clé)
INDICATORS_MAP = {
    "chomage": {
        "code": "SL.UEM.TOTL.ZS",
        "label": "Taux de chômage en France",
        "unite": "%",
        "source": "Banque Mondiale & Insee",
        "keywords": ["chômage", "chomeur", "chômeur", "chomeurs", "chômeurs", "sans-emploi"]
    },
    "inflation": {
        "code": "FP.CPI.TOTL.ZG",
        "label": "Inflation annuelle en France (prix à la consommation)",
        "unite": "%",
        "source": "Banque Mondiale & Insee",
        "keywords": ["inflation", "hausse des prix", "prix à la consommation", "coût de la vie"]
    },
    "pib_croissance": {
        "code": "NY.GDP.MKTP.KD.ZG",
        "label": "Croissance annuelle du PIB en France",
        "unite": "%",
        "source": "Banque Mondiale & Eurostat",
        "keywords": ["croissance du pib", "croissance économique", "croissance annuelle", "produit intérieur brut"]
    },
    "dette_publique": {
        "code": "GC.DOD.TOTL.GD.ZS",
        "label": "Dette publique brute (% du PIB)",
        "unite": "% du PIB",
        "source": "Banque Mondiale & Eurostat / Insee",
        "keywords": ["dette", "dette publique", "endettement", "déficit public"]
    },
    "population": {
        "code": "SP.POP.TOTL",
        "label": "Population totale en France",
        "unite": "millions d'habitants",
        "source": "Banque Mondiale & Insee",
        "keywords": ["population", "habitants", "démographie", "nombre d'habitants"]
    },
    "education_depenses": {
        "code": "SE.XPD.TOTL.GD.ZS",
        "label": "Dépenses publiques d'éducation (% du PIB)",
        "unite": "% du PIB",
        "source": "Banque Mondiale & DEPP / Insee",
        "keywords": ["dépenses d'éducation", "budget de l'éducation", "budget éducation"]
    },
    "esperance_vie": {
        "code": "SP.DYN.LE00.IN",
        "label": "Espérance de vie à la naissance en France",
        "unite": "ans",
        "source": "Banque Mondiale & Insee",
        "keywords": ["espérance de vie", "durée de vie"]
    },
    "smic": {
        "code": None,
        "label": "SMIC mensuel net en France",
        "unite": "€ net/mois",
        "source": "Insee / Service-Public (2025)",
        "keywords": ["smic", "salaire minimum"]
    },
    "retraites_pib": {
        "code": None,
        "label": "Dépenses de retraites en France (% du PIB)",
        "unite": "% du PIB",
        "source": "COR / Insee (2024)",
        "keywords": ["dépenses de retraites", "pensions de retraite", "retraites coûtent"]
    },
}

# Données de repli statistiques officielles vérifiées (en cas d'absence de connexion internet ou indicateur national fixe)
OFFLINE_BENCHMARKS = {
    "chomage": {"valeur": 7.4, "annee": "2024", "unite": "%"},
    "inflation": {"valeur": 2.3, "annee": "2024", "unite": "%"},
    "pib_croissance": {"valeur": 1.1, "annee": "2024", "unite": "%"},
    "dette_publique": {"valeur": 111.8, "annee": "2024", "unite": "% du PIB"},
    "population": {"valeur": 68.4, "annee": "2024", "unite": "millions d'habitants"},
    "education_depenses": {"valeur": 5.4, "annee": "2023", "unite": "% du PIB"},
    "esperance_vie": {"valeur": 82.5, "annee": "2024", "unite": "ans"},
    "smic": {"valeur": 1426.0, "annee": "2025", "unite": "€ net/mois"},
    "retraites_pib": {"valeur": 13.8, "annee": "2024", "unite": "% du PIB"},
}

def fetch_world_bank_indicator(indicator_code: str, country: str = "FRA") -> Optional[Dict[str, Any]]:
    """
    Interroge l'API REST publique de la Banque Mondiale pour récupérer la dernière valeur officielle disponible.
    """
    url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator_code}?format=json&per_page=5"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PFE-Assistant/2.0"})
        with urllib.request.urlopen(req, timeout=1.8) as response:
            if response.status == 200:
                data = json.loads(response.read().decode("utf-8"))
                if len(data) >= 2 and isinstance(data[1], list):
                    for record in data[1]:
                        if record.get("value") is not None:
                            return {
                                "valeur": round(float(record["value"]), 2),
                                "annee": record.get("date"),
                                "indicateur": record.get("indicator", {}).get("value")
                            }
    except Exception:
        pass
    return None

def detect_indicators(text: str) -> List[str]:
    """Identifie tous les indicateurs macro-économiques concernés dans le texte."""
    text_lower = text.lower()
    found = []
    for key, info in INDICATORS_MAP.items():
        for kw in info["keywords"]:
            if kw in text_lower:
                found.append(key)
                break
    return found


def detect_indicator(text: str) -> Optional[str]:
    """Identifie le premier indicateur macro-économique concerné dans le texte."""
    found = detect_indicators(text)
    return found[0] if found else None


def extract_numbers_from_text(text: str) -> List[str]:
    """Extrait les nombres et pourcentages cités dans le texte (en ignorant les années isolées et petits chiffres)."""
    num_core = r'\d{1,3}(?:[\s\u00a0]\d{3})+(?:[\.,]\d+)?|\d+(?:[\.,]\d+)?'
    units = r'(?:\s*(?:%|pour\s*cents?|milliards?(?:\s+d[\'’]euros?)?|millions?(?:\s+d[\'’]euros?)?|euros?|€|ans?|mois|km/h))?'
    pattern = rf'\b(?:{num_core}){units}(?!\w)'
    matches = re.findall(pattern, text, re.IGNORECASE)
    cleaned = []
    for m in matches:
        s = re.sub(r'\s+', ' ', m).strip()
        if not s:
            continue
        if s.isdigit() and (len(s) == 1 or 1900 <= int(s) <= 2099):
            continue
        if s not in cleaned:
            cleaned.append(s)
    return cleaned[:4]


def _is_percentage_str(num: str) -> bool:
    low = num.lower()
    return "%" in low or "pour cent" in low or "pourcent" in low


def _is_year_or_duration(num: str) -> bool:
    low = num.lower()
    if any(u in low for u in ("ans", "an", "mois", "km/h")):
        return True
    m = re.match(r'^(\d+)$', low.replace(" ", ""))
    if m and 1900 <= int(m.group(1)) <= 2099:
        return True
    return False


def _is_non_rate_number(num: str) -> bool:
    """Détecte les années, durées ou montants absolus qui ne sont pas des taux (%)."""
    low = num.lower()
    if any(u in low for u in ("milliard", "million", "euro", "€")):
        return True
    return _is_year_or_duration(num)


def _parse_numeric_value(num: str, unit: str) -> Optional[float]:
    m = re.search(r'\d{1,3}(?:[\s\u00a0]\d{3})+(?:[\.,]\d+)?|\d+(?:[\.,]\d+)?', num)
    if not m:
        return None
    raw = m.group(0).replace('\u00a0', '').replace(' ', '').replace(',', '.')
    val = float(raw)
    if "millions" in unit.lower() and "million" not in num.lower() and val >= 1_000_000:
        val = val / 1_000_000.0
    return val


def verify_factual_claims(text: str) -> List[Dict[str, Any]]:
    """
    Vérifie les données factuelles d'un texte d'opinion de manière déterministe.
    Gère correctement les pourcentages collés (ex: 25%), les textes à plusieurs chiffres
    (en filtrant années/durées/montants face à un taux %) et les multi-indicateurs.
    """
    indicator_keys = detect_indicators(text)
    numbers_found = extract_numbers_from_text(text)
    results = []

    if indicator_keys:
        # Pour les indicateurs en %, on privilégie les chiffres en % et on ignore années/durées/montants
        pct_numbers = [n for n in numbers_found if _is_percentage_str(n)]
        rate_candidates = [n for n in numbers_found if not _is_non_rate_number(n)]

        used_numbers = set()
        for indicator_key in indicator_keys[:2]:
            meta = INDICATORS_MAP[indicator_key]
            live_data = fetch_world_bank_indicator(meta["code"]) if meta.get("code") else None

            if live_data:
                ref_val = live_data["valeur"]
                if indicator_key == "population" and ref_val >= 1_000_000:
                    ref_val = round(ref_val / 1_000_000.0, 2)
                ref_year = live_data["annee"]
                source_tag = f"Banque Mondiale ({ref_year}) / Insee"
            else:
                fallback = OFFLINE_BENCHMARKS[indicator_key]
                ref_val = fallback["valeur"]
                ref_year = fallback["annee"]
                source_tag = meta.get("source") or f"Insee / Eurostat ({ref_year})"

            unit = meta.get("unite", "%")
            if "%" in unit:
                pool = pct_numbers or rate_candidates
            else:
                pool = [n for n in numbers_found if not _is_percentage_str(n) and not _is_year_or_duration(n)]

            if len(indicator_keys) > 1 and pool:
                avail = [n for n in pool if n not in used_numbers] or pool
                kw_pos = min((text.lower().find(kw) for kw in meta["keywords"] if kw in text.lower()), default=0)
                closest = min(avail, key=lambda n: (0 if text.find(n) >= kw_pos else 1, abs(text.find(n) - kw_pos)))
                used_numbers.add(closest)
                target_numbers = [closest]
            else:
                target_numbers = pool or ["Chiffre non précisé"]

            for num in target_numbers[:2]:
                delta = None
                sign = ""
                verdict_clair = f"Valeur officielle de référence : {ref_val} {unit}."

                val_float = _parse_numeric_value(num, unit)
                if val_float is not None:
                    try:
                        delta = round(val_float - ref_val, 2)
                        sign = "+" if delta > 0 else ""

                        if abs(delta) <= 1.0:
                            verdict_clair = f"Le chiffre cité ({num}) est très proche de la réalité officielle ({ref_val} {unit})."
                        elif delta > 0:
                            verdict_clair = f"Le chiffre cité ({num}) est nettement supérieur à la réalité officielle ({ref_val} {unit}), soit un écart de {sign}{delta} points !"
                        else:
                            verdict_clair = f"Le chiffre cité ({num}) est inférieur à la réalité officielle ({ref_val} {unit}), soit un écart de {delta} points."
                    except Exception:
                        verdict_clair = f"Valeur officielle de référence : {ref_val} {unit}."

                results.append({
                    "type_verification": "comparaison_disponible",
                    "chiffre_texte": num,
                    "chiffre_officiel": f"{ref_val} {unit}",
                    "indicateur_nom": meta["label"],
                    "source": source_tag,
                    "ecart": f"{sign}{delta} points" if delta is not None else "Non calculable",
                    "verdict_clair": verdict_clair,
                    "statut": "Vérifié sur source statistique officielle",
                    "chiffre": num,
                    "analyse": f"Chiffre cité : {num} vs Réalité officielle : {ref_val} {unit} ({source_tag}). {verdict_clair}"
                })

    elif numbers_found:
        joined = ", ".join(numbers_found)
        results.append({
            "type_verification": "hors_indicateurs_macro",
            "chiffre_texte": joined,
            "chiffre_officiel": "Non couvert par les séries macroéconomiques automatiques",
            "indicateur_nom": "Chiffre(s) spécifique(s) à vérifier",
            "source": "Étude ou source primaire à consulter (Insee, Eurostat, OCDE)",
            "ecart": "N/A",
            "verdict_clair": f"Chiffre(s) repéré(s) : {joined}. Ces données ne correspondent pas aux indicateurs économiques suivis automatiquement ; vérifiez la source primaire, l'année et l'échantillon.",
            "statut": "Hors périmètre statistique direct",
            "chiffre": joined,
            "analyse": f"Chiffre(s) repéré(s) ({joined}) hors des séries automatiques : vérifiez la méthodologie et la source citée."
        })
    else:
        results.append({
            "type_verification": "sans_chiffre",
            "chiffre_texte": "Aucun chiffre cité",
            "chiffre_officiel": "N/A",
            "indicateur_nom": "Aucun",
            "source": "Non applicable",
            "ecart": "N/A",
            "verdict_clair": "Aucune donnée chiffrée n'est avancée dans ce texte. L'argumentation repose uniquement sur des jugements d'opinion ou des idées sans statistiques à vérifier.",
            "statut": "Information qualitative / sans chiffre",
            "chiffre": "Aucun chiffre",
            "analyse": "Le texte ne comporte pas de donnée chiffrée mesurable."
        })

    return results

if __name__ == "__main__":
    t1 = "Le chômage a explosé à 25% cette année selon les critiques !"
    print("Test 1 (Chômage) :", json.dumps(verify_factual_claims(t1), ensure_ascii=False, indent=2))
    t2 = "Ce projet est une honte absolue pour notre pays."
    print("Test 2 (Sans chiffre) :", json.dumps(verify_factual_claims(t2), ensure_ascii=False, indent=2))
