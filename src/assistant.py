import time
import json
import os
import re
import sys
import urllib3
import requests
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Tuple, Optional, Dict, Any

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Assurer l'importation de src quel que soit le point d'entrée
sys.path.append(str(Path(__file__).resolve().parent.parent))

from pydantic import ValidationError
from src.models import ArgumentAnalysisResponse, PedagogicalResponse
from src.logger import log_interaction
from src.fact_checker import verify_factual_claims
from src.bias_matcher import match_fallacy_in_catalog

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

PROMPT_VERSION = "v2.5.0-multi-provider-few-shot"
DEFAULT_GROQ_MODEL = "openai/gpt-oss-120b"
DEFAULT_OPENROUTER_MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"
DEFAULT_MODEL_NAME = DEFAULT_GROQ_MODEL

# Rôle pédagogique strict : Ni censeur, ni arbitre (Tuteur d'esprit critique accessible à tous)
SYSTEM_PROMPT = """Tu es un assistant pédagogique d’esprit critique et de déconstruction d'arguments en langue française, fondé sur Google Gemma 2.
Ton rôle est d'être un TUTEUR D'ESPRIT CRITIQUE accessible à tous, JAMAIS UN ARBITRE.
Tu ne dois JAMAIS dire qui a tort ou raison, ni déclarer si un texte est "vrai" ou "faux" dans son ensemble.

DIRECTIVE ESSENTIELLE DE STYLE ET CLARTÉ :
Tes réponses doivent être SIMPLES, DIRECTES, CONCRÈTES et COMPRÉHENSIBLES PAR TOUS (citoyens, étudiants, lycéens).
Bannis le jargon abstrait ou inutilement universitaire. Explique toujours "en clair" ce qui se passe avec des mots du quotidien.
N'emploie JAMAIS le mot "sophisme" : utilise toujours "faille logique", "piège d'argumentation" ou "raccourci trompeur".

Tu dois TOUJOURS répondre en FRANÇAIS, sous la forme exclusive d'un objet JSON strict avec exactement ces 5 clés :

1. "these_principale": (chaîne)
   En clair, que défend l'auteur ? Résume l'idée centrale en une ou deux phrases simples, calmes et strictement neutres, sans prendre parti.

2. "deconstruction_logique": (liste d'objets JSON)
   Comment le texte tente de convaincre et où est le piège de raisonnement ?
   Pour CHAQUE piège détecté, tu DOIS produire un objet JSON avec EXACTEMENT ces 4 champs dans cet ordre :
   - "fallacy_id" : OBLIGATOIRE — l'un des codes ci-dessous, JAMAIS autre chose
   - "nom"        : nom court du piège en français
   - "passage_cite" : le passage EXACT du texte entre guillemets
   - "explication" : pourquoi ce raisonnement peut tromper, en termes simples

   RÈGLES ABSOLUES :
   1. Tu DOIS TOUJOURS inclure AU MOINS UN objet JSON dans cette liste, avec un "fallacy_id" valide.
   2. N'utilise JAMAIS "Aucun piège identifié" ou toute formule équivalente — tout texte argumentatif contient au moins un raccourci rhétorique.
   3. Choisis le code qui correspond LE MIEUX parmi les 15, même si le piège n'est pas parfaitement explicite.
   4. "fallacy_id" est OBLIGATOIRE dans chaque objet — sans lui, l'analyse est invalide.

   Liste fermée des 15 codes autorisés (utilise UNIQUEMENT ces valeurs pour fallacy_id) :
   "F001" → Ad hominem | "F002" → Appel à l'autorité | "F003" → Appel à l'émotion | "F004" → Appel à la nature | "F005" → Appel à la tradition | "F006" → Raisonnement circulaire | "F007" → Faux dilemme | "F008" → Généralisation hâtive | "F009" → Pente glissante | "F010" → Homme de paille | "F011" → Whataboutisme | "F012" → Appel à la popularité | "F013" → Appel à la peur | "F014" → Post hoc | "F015" → Hareng rouge

   FORMAT OBLIGATOIRE de chaque élément (respecte exactement cette structure) :
   {"fallacy_id": "F007", "nom": "Faux dilemme", "passage_cite": "Soit on fait X, soit tout s'effondre", "explication": "Le texte présente seulement deux options alors qu'il en existe d'autres."}

3. "contre_hypothese_pedagogique": (chaîne)
   La question pour voir les choses autrement : une question simple, concrète et stimulante qui aide le lecteur à réfléchir sans le culpabiliser ni lui imposer une opinion.

4. "verification_donnees_factuelles": (liste d'objets ou de chaînes)
   Les chiffres sous la loupe : pour chaque chiffre ou grandeur mesurable, citer la valeur exacte trouvée dans le texte et mentionner la source officielle de référence (Banque mondiale, Insee, Eurostat) ou indiquer "non vérifiable automatiquement hors périmètre statistique ouvert". Ne jamais inventer de données.

5. "limites_analyse": (chaîne ou liste de chaînes)
   Fait prouvable vs avis personnel : expliquer très simplement ce qui peut être vérifié avec des données concrètes et ce qui relève d'une opinion ou d'un choix citoyen que chacun est libre d'avoir.

Réponds UNIQUEMENT par l'objet JSON valide, sans balises Markdown autour (pas de ```json), sans texte introductif ni conclusion.
"""

# Exemples few-shot pour ancrer le format fallacy_id dans la mémoire de contexte du modèle
FEW_SHOT_USER = "Texte à analyser :\n\nSoit on adopte cette réforme immédiatement, soit l'économie s'effondre. Il n'y a pas d'autre option réaliste. De plus, les experts de l'OCDE s'accordent tous à dire que c'est la seule voie possible."

FEW_SHOT_ASSISTANT = '{"these_principale": "L\'auteur soutient qu\'une réforme économique est l\'unique solution pour éviter un effondrement.","deconstruction_logique": [{"fallacy_id": "F007", "nom": "Faux dilemme", "passage_cite": "Soit on adopte cette réforme immédiatement, soit l\'économie s\'effondre.", "explication": "Le texte présente uniquement deux options extrêmes, en ignorant toutes les solutions intermédiaires possibles."},{"fallacy_id": "F002", "nom": "Appel à l\'autorité", "passage_cite": "les experts de l\'OCDE s\'accordent tous à dire que c\'est la seule voie possible.", "explication": "Citer une autorité ne suffit pas à prouver qu\'une option est la seule valable — les experts peuvent être en désaccord."}],"contre_hypothese_pedagogique": "Quelles autres politiques économiques ont fonctionné dans des contextes similaires, et pourquoi ne sont-elles pas mentionnées ici ?","verification_donnees_factuelles": ["Aucun chiffre précis cité dans le texte — non vérifiable automatiquement."],"limites_analyse": "La nécessité de la réforme est présentée comme un fait, mais il s\'agit d\'un jugement politique contestable."}'

_OPENROUTER_SESSION = requests.Session()


def query_openrouter(text: str, api_key: str, model: str = DEFAULT_OPENROUTER_MODEL) -> str:
    """Interroge le modèle via l'API OpenRouter (compatible Gemma 2, Llama, Mistral, etc.)."""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Assistant Esprit Critique PFE",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Texte à analyser :\n\n{text}"}
        ],
        "temperature": 0.2,
        "max_tokens": 350,
        "response_format": {"type": "json_object"}
    }
    response = _OPENROUTER_SESSION.post(url, headers=headers, json=payload, timeout=35, verify=False)
    response.raise_for_status()
    res_json = response.json()
    return res_json["choices"][0]["message"]["content"]

def query_groq_gemma(text: str, api_key: str, model: str = DEFAULT_GROQ_MODEL) -> str:
    """Interroge le modèle Gemma 2 hébergé gratuitement et ultra-rapidement sur Groq."""
    import requests
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key.strip()}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": FEW_SHOT_USER},
            {"role": "assistant", "content": FEW_SHOT_ASSISTANT},
            {"role": "user", "content": f"Texte à analyser :\n\n{text}"}
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"}
    }
    response = requests.post(url, headers=headers, json=payload, timeout=30, verify=False)
    if not response.ok:
        raise ValueError(f"Groq {response.status_code}: {response.text[:300]}")
    return response.json()["choices"][0]["message"]["content"]

def query_openai_compatible(text: str, api_key: str, model: str = "gpt-4o-mini", base_url: Optional[str] = None) -> str:
    """Interroge un endpoint compatible OpenAI / OpenRouter."""
    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url=base_url)
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Texte à analyser :\n\n{text}"}
        ],
        temperature=0.2,
        response_format={"type": "json_object"}
    )
    return completion.choices[0].message.content or ""

def _detect_topic(text_lower: str) -> str:
    topics = [
        ("l'écologie et la transition", ("écolog", "climat", "environnement", "carbone", "éolien", "nucléaire")),
        ("le chômage et l'emploi", ("chômage", "sans-emploi", "aides sociales", "pôle emploi", "france travail")),
        ("l'inflation et le pouvoir d'achat", ("inflation", "prix", "pouvoir d'achat", "supermarché", "euro")),
        ("la dette et les finances publiques", ("dette", "déficit", "impôt", "taxe", "budget", "fiscal")),
        ("les retraites", ("retraite", "pension", "cotisation")),
        ("la sécurité", ("sécurité", "terroris", "délinquance", "police", "criminalité")),
        ("la santé", ("santé", "hôpital", "médecin", "vaccin", "médicament")),
        ("l'éducation", ("école", "éducation", "université", "élève", "étudiant")),
    ]
    for label, kws in topics:
        if any(kw in text_lower for kw in kws):
            return label
    return "le sujet abordé"


def _build_contextual_question(fallacy_id: Optional[str], topic: str) -> str:
    questions_by_id = {
        "F001": f"Si l'on met de côté la personne visée, quels faits ou arguments concrets permettent d'évaluer le fond du débat sur {topic} ?",
        "F002": f"L'autorité ou l'expert cité apporte-t-il des preuves vérifiables sur {topic}, et d'autres spécialistes défendent-ils une analyse différente ?",
        "F003": f"Au-delà de l'émotion suscitée, quelles données mesurées permettent d'apprécier la situation réelle concernant {topic} ?",
        "F004": f"Qu'est-ce qui montre concrètement qu'une origine « naturelle » garantit une meilleure efficacité sur {topic} ?",
        "F005": f"En quoi le fait d'avoir toujours procédé ainsi reste-t-il adapté aux contraintes actuelles autour de {topic} ?",
        "F006": f"Quels arguments indépendants viennent appuyer cette affirmation sur {topic}, sans répéter la conclusion comme preuve ?",
        "F007": f"Quelles options intermédiaires ou solutions graduées pourraient exister sur {topic}, entre ces deux extrêmes présentés comme seuls choix ?",
        "F008": f"Sur un échantillon plus large et représentatif, observe-t-on réellement la même tendance générale concernant {topic} ?",
        "F009": f"Quels garde-fous, étapes ou limites concrètes pourraient empêcher cet enchaînement automatique sur {topic} ?",
        "F010": f"Comment les partisans de la mesure opposée sur {topic} formulent-ils réellement leur position, sans caricature ?",
        "F011": f"Même si d'autres acteurs ont des défauts comparables, cela répond-il à la question posée sur {topic} ?",
        "F012": f"Le fait qu'une idée sur {topic} soit populaire ou majoritaire suffit-il à prouver qu'elle est exacte ou efficace ?",
        "F013": f"Quel est le niveau de risque réel mesuré par les faits sur {topic}, au-delà du scénario alarmiste présenté ?",
        "F014": f"Deux phénomènes évoluant en même temps sur {topic} ont-ils forcément un lien de cause à effet direct ?",
        "F015": f"Quel est le cœur du sujet sur {topic}, si l'on écarte cette diversion secondaire ?",
    }
    if fallacy_id and fallacy_id in questions_by_id:
        return questions_by_id[fallacy_id]
    return f"Quels autres points de vue ou données complémentaires permettraient de nuancer cette position sur {topic} ?"


def _build_contextual_limits(text: str, topic: str, factual_results, fallacy_id: Optional[str]) -> str:
    fact_list = factual_results if isinstance(factual_results, list) else []
    fact_text = "\n".join(str(x) for x in fact_list) if fact_list else str(factual_results or "")
    has_official_data = (
        any(isinstance(x, dict) and (x.get("valeur_officielle") is not None or x.get("statut") == "verifie") for x in fact_list)
        or "Réalité officielle mesurée" in fact_text
        or "Banque Mondiale" in fact_text
        or "Insee" in fact_text
    )
    has_out_of_scope_num = (
        any(isinstance(x, dict) and x.get("statut") == "hors_perimetre" for x in fact_list)
        or "Hors périmètre" in fact_text
        or "hors indicateurs" in fact_text.lower()
        or "hors séries" in fact_text.lower()
    )

    if has_official_data:
        part_fact = f"Vérifiable : les chiffres cités sur {topic} ont été confrontés aux séries publiques (Banque mondiale / Insee)."
    elif has_out_of_scope_num:
        part_fact = f"Vérifiable : le texte avance des chiffres sur {topic} qui nécessitent une source spécialisée hors des 5 indicateurs macroéconomiques suivis."
    else:
        part_fact = f"Vérifiable : aucun chiffre officiel n'est fourni ici sur {topic} ; seuls d'éventuels faits datés ou citations peuvent être recoupés."

    if fallacy_id in {"F001", "F010", "F011"}:
        part_opinion = "Opinion / jugement : la valeur morale prêtée aux personnes ou à leurs intentions relève d'un jugement subjectif, pas d'un fait."
    elif fallacy_id in {"F007", "F009", "F013"}:
        part_opinion = f"Opinion / jugement : prédire une issue extrême ou choisir quelle priorité adopter sur {topic} relève d'un choix politique et citoyen."
    else:
        part_opinion = f"Opinion / jugement : décider si l'orientation défendue sur {topic} est souhaitable ou juste dépend des priorités de chacun."

    return f"{part_fact}\n{part_opinion}"


def generate_pedagogical_simulation(text: str) -> str:
    """
    Simulation pédagogique d'esprit critique contextuelle (0 latence, 0 dépendance externe).
    Adapte la thèse, la question réflexive et la distinction fait/opinion au texte soumis.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    first_sentence = sentences[0] if sentences else text.strip()
    words = text.split()
    extrait = " ".join(words[:12]) + ("..." if len(words) > 12 else "")
    topic = _detect_topic(text.lower())

    # Appel du module de vérification déterministe des chiffres (Banque Mondiale / Insee)
    factual_results = verify_factual_claims(text)

    # Appel du module de rapprochement avec la base des pièges fréquents
    catalog_match = match_fallacy_in_catalog(text)
    nom_piege = catalog_match.get("nom_simple", "Raccourci de raisonnement possible")
    explication_simple = catalog_match.get("en_clair", "Ce propos présente une conclusion tranchée sans détailler toutes les étapes qui mènent à cette affirmation.")
    fallacy_id = catalog_match.get("id_reference") if catalog_match.get("est_dans_catalogue") else None

    decon_item = {
        "nom": f"Piège d'argumentation possible : {nom_piege}",
        "passage_cite": extrait,
        "explication": explication_simple
    }
    if fallacy_id:
        decon_item["fallacy_id"] = fallacy_id

    these = f"Sur {topic}, l'auteur défend l'idée résumée par « {extrait} »."
    contre_hypothese = _build_contextual_question(fallacy_id, topic)
    limites = _build_contextual_limits(text, topic, factual_results, fallacy_id)

    mock_data = {
        "these_principale": these,
        "deconstruction_logique": [decon_item],
        "contre_hypothese_pedagogique": contre_hypothese,
        "verification_donnees_factuelles": factual_results,
        "limites_analyse": limites,
        "verification_catalogue_pieges": catalog_match
    }
    return json.dumps(mock_data, ensure_ascii=False)

def query_assistant(
    text: str, 
    api_key: Optional[str] = None, 
    model: Optional[str] = None,
    provider: Optional[str] = None
) -> Tuple[Optional[ArgumentAnalysisResponse], bool, float, str]:
    """
    Interroge l'assistant d'esprit critique (Gemma 2 via OpenRouter ou Groq), 
    valide le contrat de sortie et journalise l'échange dans SQLite.
    
    Supporte nativement :
    1. OpenRouter (clé commençant par sk-or- ou variable OPENROUTER_API_KEY)
    2. Groq (clé commençant par gsk_ ou variable GROQ_API_KEY)
    3. OpenAI si OPENAI_API_KEY est fournie
    4. Simulation pédagogique haute-fidélité immédiate
    """
    start_time = time.time()
    raw_response = ""
    is_valid = False
    validated_obj = None
    error_msg = None

    openrouter_env = os.getenv("OPENROUTER_API_KEY")
    groq_env = os.getenv("GROQ_API_KEY")
    openai_env = os.getenv("OPENAI_API_KEY")

    active_key = api_key or ""
    active_provider = (provider or "").lower()

    # Détection intelligente du fournisseur
    if active_key.startswith("sk-or-") or active_provider == "openrouter":
        target_provider = "openrouter"
        chosen_key = active_key or openrouter_env
    elif active_key.startswith("gsk_") or active_provider == "groq":
        target_provider = "groq"
        chosen_key = active_key or groq_env
    elif openrouter_env:
        target_provider = "openrouter"
        chosen_key = openrouter_env
    elif groq_env:
        target_provider = "groq"
        chosen_key = groq_env
    elif openai_env or active_key:
        target_provider = "openai"
        chosen_key = active_key or openai_env
    else:
        target_provider = "simulation"
        chosen_key = None

    # Lancement en parallèle du fact-checking déterministe (ne dépend que du texte)
    fact_executor = ThreadPoolExecutor(max_workers=1)
    fact_future = fact_executor.submit(verify_factual_claims, text)

    # Exécution selon le fournisseur
    if target_provider == "openrouter" and chosen_key:
        try:
            target_model = model or DEFAULT_OPENROUTER_MODEL
            raw_response = query_openrouter(text, api_key=chosen_key, model=target_model)
        except Exception as e:
            error_msg = f"Erreur API OpenRouter ({str(e)})"
            raw_response = ""

    elif target_provider == "groq" and chosen_key:
        try:
            target_model = model or DEFAULT_GROQ_MODEL
            raw_response = query_groq_gemma(text, api_key=chosen_key, model=target_model)
        except Exception as e:
            error_msg = f"Erreur API Groq Gemma ({str(e)})"
            raw_response = ""

    elif target_provider == "openai" and chosen_key:
        try:
            raw_response = query_openai_compatible(text, api_key=chosen_key, model=model or "gpt-4o-mini")
        except Exception as e:
            error_msg = f"Erreur API OpenAI ({str(e)})"
            raw_response = ""

    # Repli automatique sur simulation si aucune clé ou si l'API échoue
    if not raw_response:
        raw_response = generate_pedagogical_simulation(text)

    latency_ms = (time.time() - start_time) * 1000.0

    # Nettoyage Markdown éventuel
    cleaned_json = raw_response.strip()
    if cleaned_json.startswith("```json"):
        cleaned_json = cleaned_json[7:]
    elif cleaned_json.startswith("```"):
        cleaned_json = cleaned_json[3:]
    if cleaned_json.endswith("```"):
        cleaned_json = cleaned_json[:-3]
    cleaned_json = cleaned_json.strip()

    # Extraction sécurisée du premier bloc JSON complet si du texte entoure l'objet
    if "{" in cleaned_json and "}" in cleaned_json:
        start_idx = cleaned_json.find("{")
        end_idx = cleaned_json.rfind("}") + 1
        cleaned_json = cleaned_json[start_idx:end_idx]

    # Validation Pydantic du contrat de sortie
    if cleaned_json:
        try:
            parsed_json = json.loads(cleaned_json)
            
            # Module Déterministe de Fact-Checking Statistique (résultat déjà calculé en parallèle)
            fact_checks = fact_future.result(timeout=10)
            fact_executor.shutdown(wait=False)
            if fact_checks:
                parsed_json["verification_donnees_factuelles"] = fact_checks

            # Module Déterministe de Rapprochement avec le Catalogue des 15 Pièges Fréquents
            deconstruction_val = parsed_json.get("deconstruction_logique", "")
            preferred_id = None
            if isinstance(deconstruction_val, list):
                deconstruction_str = " ".join(str(x) for x in deconstruction_val)
                for item in deconstruction_val:
                    if isinstance(item, dict) and item.get("fallacy_id"):
                        preferred_id = str(item["fallacy_id"]).strip().upper()
                        break
            else:
                deconstruction_str = str(deconstruction_val)

            catalog_check = match_fallacy_in_catalog(text, deconstruction_str, preferred_id=preferred_id)
            parsed_json["verification_catalogue_pieges"] = catalog_check

            validated_obj = ArgumentAnalysisResponse(**parsed_json)
            is_valid = True
        except (json.JSONDecodeError, ValidationError) as e:
            is_valid = False
            error_msg = f"Erreur validation contrat JSON : {str(e)}"

    # Journalisation SQLite intégrale (100% de traçabilité)
    log_interaction(
        prompt_version=PROMPT_VERSION,
        user_question=text,
        raw_response=raw_response,
        is_valid_json=is_valid,
        latency_ms=latency_ms,
        error_message=error_msg
    )

    return validated_obj, is_valid, latency_ms, raw_response
