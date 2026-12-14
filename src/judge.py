"""
Juge LLM pour l'évaluation de la qualité de détection des sophismes.
Inspiré du LLM-as-judge du projet IA Générative (internship assistant).

Le juge est indépendant du modèle évalué :
- Modèle évalué : openai/gpt-oss-120b (Groq)
- Modèle juge   : openai/gpt-oss-20b (Groq) — différent pour éviter le biais circulaire

Usage :
    from src.judge import judge_fallacy_detection, judge_ground_truth_match
"""

import json
import requests
import os
import urllib3
from src.models import VALID_FALLACY_IDS

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

JUDGE_MODEL = "openai/gpt-oss-20b"

JUDGE_SYSTEM = (
    "Tu es un expert en rhétorique et pensée critique. "
    "Tu évalues si une analyse argumentative identifie correctement un piège de raisonnement. "
    "Réponds UNIQUEMENT en JSON valide, sans aucun texte autour."
)

_JUDGE_P2B_TEMPLATE = """\
TEXTE ARGUMENTATIF (extrait) :
{text}

ANALYSE PROPOSÉE PAR LE MODÈLE (champ deconstruction_logique) :
{deconstruction}

Question : Cette analyse identifie-t-elle correctement AU MOINS UN vrai piège de raisonnement ou raccourci rhétorique réellement présent dans ce texte ?

Critères d'une réponse "correct: true" :
1. Le piège mentionné existe réellement dans le texte (pas inventé).
2. L'explication est pertinente et cohérente avec le passage cité.
3. Ce n'est PAS "Aucun piège identifié" ou équivalent.

Réponds en JSON : {{"correct": true_ou_false, "reasoning": "une phrase courte"}}"""

_JUDGE_P2C_TEMPLATE = """\
TEXTE ARGUMENTATIF (extrait) :
{text}

ANALYSE PROPOSÉE PAR LE MODÈLE :
{deconstruction}

SOPHISMES ATTENDUS (ground truth) :
{ground_truth_desc}

Question : L'analyse du modèle identifie-t-elle un piège du MÊME TYPE que l'un des sophismes attendus ci-dessus ?
(Pas forcément le même nom exact — l'idée générale suffit.)

Réponds en JSON : {{"matches": true_ou_false, "reasoning": "une phrase courte"}}"""


def _call_judge(prompt: str, api_key: str) -> dict:
    """Appelle llama-3.1-8b-instant comme juge via Groq."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key.strip()}", "Content-Type": "application/json"}
    payload = {
        "model": JUDGE_MODEL,
        "messages": [
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=20, verify=False)
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"]
    return json.loads(raw)


def _format_decon(raw_decon) -> str:
    """Convertit raw_decon en texte lisible pour le juge."""
    if isinstance(raw_decon, str):
        return raw_decon[:600]
    if isinstance(raw_decon, list):
        parts = []
        for item in raw_decon:
            if isinstance(item, dict):
                nom = item.get("nom", "")
                expl = item.get("explication", "")
                cite = item.get("passage_cite", "")
                parts.append(f"- {nom} : « {cite[:100]} » — {expl[:150]}")
            else:
                parts.append(f"- {str(item)[:200]}")
        return "\n".join(parts[:3])
    return str(raw_decon)[:600]


def judge_fallacy_detection(original_text: str, raw_decon, api_key: str) -> dict:
    """
    Évalue si le modèle a correctement identifié un sophisme (Porte 2b).

    Returns:
        {"correct": bool, "reasoning": str, "judge_called": True}
    """
    if not api_key:
        return {"correct": False, "reasoning": "Pas de clé API juge", "judge_called": False}
    try:
        prompt = _JUDGE_P2B_TEMPLATE.format(
            text=original_text[:500],
            deconstruction=_format_decon(raw_decon),
        )
        result = _call_judge(prompt, api_key)
        return {
            "correct": bool(result.get("correct", False)),
            "reasoning": result.get("reasoning", ""),
            "judge_called": True,
        }
    except Exception as e:
        return {"correct": False, "reasoning": f"Erreur juge: {e}", "judge_called": False}


def judge_ground_truth_match(original_text: str, raw_decon, ground_truth_ids: list, api_key: str) -> dict:
    """
    Évalue si le modèle a identifié le bon type de sophisme (Porte 2c).

    Returns:
        {"matches": bool, "reasoning": str, "judge_called": True}
    """
    if not api_key or not ground_truth_ids:
        return {"matches": False, "reasoning": "Pas de clé ou ground truth vide", "judge_called": False}
    try:
        gt_desc = ", ".join(
            f"{fid} ({VALID_FALLACY_IDS.get(fid, fid)})" for fid in ground_truth_ids
        )
        prompt = _JUDGE_P2C_TEMPLATE.format(
            text=original_text[:500],
            deconstruction=_format_decon(raw_decon),
            ground_truth_desc=gt_desc,
        )
        result = _call_judge(prompt, api_key)
        return {
            "matches": bool(result.get("matches", False)),
            "reasoning": result.get("reasoning", ""),
            "judge_called": True,
        }
    except Exception as e:
        return {"matches": False, "reasoning": f"Erreur juge: {e}", "judge_called": False}
