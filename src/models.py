from typing import List, Optional, Union, Dict, Any
from pydantic import BaseModel, Field, field_validator

# Liste fermée des 15 pièges d'argumentation reconnus — partagée avec le SYSTEM_PROMPT et run_baseline.py
VALID_FALLACY_IDS: dict[str, str] = {
    "F001": "Ad hominem",
    "F002": "Appel à l'autorité",
    "F003": "Appel à l'émotion",
    "F004": "Appel à la nature",
    "F005": "Appel à la tradition",
    "F006": "Raisonnement circulaire",
    "F007": "Faux dilemme",
    "F008": "Généralisation hâtive",
    "F009": "Pente glissante",
    "F010": "Homme de paille",
    "F011": "Whataboutisme",
    "F012": "Appel à la popularité",
    "F013": "Appel à la peur",
    "F014": "Post hoc",
    "F015": "Hareng rouge",
}

# Mapping nom → fallacy_id pour inférer l'ID quand le modèle ne l'inclut pas
FALLACY_NAME_TO_ID: dict[str, str] = {
    "ad hominem": "F001",
    "attaque personnelle": "F001",
    "attaque ad hominem": "F001",
    "appel à l'autorité": "F002",
    "appel a l'autorite": "F002",
    "appel à l'émotion": "F003",
    "appel a l'emotion": "F003",
    "appel à la nature": "F004",
    "appel à la tradition": "F005",
    "raisonnement circulaire": "F006",
    "faux dilemme": "F007",
    "fausse dichotomie": "F007",
    "tout ou rien": "F007",
    "généralisation hâtive": "F008",
    "generalisation hative": "F008",
    "généralisation": "F008",
    "preuve anecdotique": "F008",
    "pente glissante": "F009",
    "effet domino": "F009",
    "homme de paille": "F010",
    "caricature": "F010",
    "strawman": "F010",
    "whataboutisme": "F011",
    "tu quoque": "F011",
    "appel à la popularité": "F012",
    "appel a la popularite": "F012",
    "ad populum": "F012",
    "appel à la peur": "F013",
    "appel a la peur": "F013",
    "post hoc": "F014",
    "fausse causalité": "F014",
    "fausse causalite": "F014",
    "non sequitur": "F014",
    "hareng rouge": "F015",
    "diversion": "F015",
    # Noms alternatifs utilisés par Gemma (nommage descriptif)
    "tout noir": "F007",
    "tout blanc": "F007",
    "fausse alternative": "F007",
    "deux seules options": "F007",
    "choix binaire": "F007",
    "corde sensible": "F003",
    "coup de massue": "F003",
    "appel aux émotions": "F003",
    "appel aux emotions": "F003",
    "manipulation émotionnelle": "F003",
    "glissement progressif": "F009",
    "escalade incontrôlée": "F009",
    "cascade catastrophique": "F009",
    "si on permet": "F009",
    "post hoc ergo": "F014",
    "corrélation n'est pas": "F014",
    "argument d'autorité": "F002",
    "argument de la majorité": "F012",
    "tout le monde le fait": "F012",
    "bandwagon": "F012",
    "appel à la tradition": "F005",
    "on a toujours": "F005",
    "retour à la nature": "F004",
    "naturellement meilleur": "F004",
    "peur irrationnelle": "F013",
    "catastrophe imminente": "F013",
    "menace": "F013",
    "et toi aussi": "F011",
    "tu quoque": "F011",
    "distraction": "F015",
    "sujet différent": "F015",
    "effet de foule": "F012",
    "tout le monde dit": "F012",
    "grand nombre de personnes": "F012",
    "millions d'utilisateurs": "F012",
    "avis général": "F012",
    "avis de la majorité": "F012",
    "pensée magique": "F003",
    "culpabilisation": "F003",
    "appel à la pitié": "F003",
    "cause à effet abusive": "F014",
    "suite de faits": "F014",
    "corrélation temporelle": "F014",
    "raccourci logique": "F014",
    "sophisme naturaliste": "F004",
    "appel à la nature": "F004",
    "toujours été ainsi": "F005",
    "nos ancêtres": "F005",
    "il suffit de demander": "F006",
    "cercle vicieux": "F006",
    "déformer les propos": "F010",
    "version caricaturale": "F010",
    "image déformée": "F010",
    "attaque ad hominem": "F001",
    "attaquer la crédibilité": "F001",
    "discréditer la source": "F001",
    "expert dit": "F002",
    "les études montrent": "F002",
    "science dit": "F002",
    "si on accepte": "F009",
    "mènera inévitablement": "F009",
    "dérive progressive": "F009",
    "c'est naturel donc c'est bon": "F004",
    "naturel donc c'est bon": "F004",
    "naturel est meilleur": "F004",
    "tirer une règle générale": "F008",
    "règle générale d'un seul": "F008",
    "un seul cas": "F008",
    "exemple unique": "F008",
    "un cas particulier": "F008",
}

def infer_fallacy_id(nom: str) -> str | None:
    """Infère un fallacy_id F001-F015 depuis le nom du piège (insensible à la casse)."""
    if not nom:
        return None
    nom_lower = nom.lower()
    for keyword, fid in FALLACY_NAME_TO_ID.items():
        if keyword in nom_lower:
            return fid
    return None

class FailleLogiqueItem(BaseModel):
    fallacy_id: Optional[str] = Field(None, description="Identifiant dans la liste fermée (F001–F015).")
    nom: str = Field(..., description="Nom de la faille logique ou du piège d'argumentation (ex: Caricature, Faux dilemme, Attaque personnelle).")
    passage_cite: str = Field(..., description="Extrait textuel précis illustrant ce raccourci.")
    explication: str = Field(..., description="Explication neutre du problème de raisonnement.")

# Alias pour compatibilité
SophismeItem = FailleLogiqueItem

class ArgumentAnalysisResponse(BaseModel):
    """
    Contrat de sortie strict imposé à l'assistant d'esprit critique (Modèle Gemma).
    Chaque analyse d'argument doit respecter cette structure en 5 blocs standardisés.
    """
    these_principale: str = Field(
        ..., 
        description="Reformulation neutre et synthétique de la thèse défendue par l'auteur."
    )
    deconstruction_logique: Union[str, List[Union[str, Dict[str, Any]]]] = Field(
        ..., 
        description="Décomposition méthodique du raisonnement (prémisses, enchaînements et failles logiques avec citation exacte)."
    )
    contre_hypothese_pedagogique: str = Field(
        ..., 
        description="Question ou perspective contradictoire amenant le lecteur à réfléchir sans prise de position partisane."
    )
    verification_donnees_factuelles: Union[str, List[Union[str, Dict[str, Any]]]] = Field(
        ..., 
        description="Chiffres et données quantitatives cités, avec mention de la source officielle (Insee, Eurostat, Banque mondiale) ou 'non vérifiable automatiquement'."
    )
    limites_analyse: Union[str, List[str]] = Field(
        ..., 
        description="Distinction explicite entre ce qui relève du fait vérifiable et ce qui relève du jugement de valeur / opinion."
    )
    verification_catalogue_pieges: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Vérification et rapprochement avec la base des 15 pièges d'argumentation les plus fréquents (fallacy_catalog)."
    )

    @field_validator("these_principale", mode="before")
    def sanitize_these(cls, v):
        if isinstance(v, dict):
            return v.get("these") or v.get("resume") or str(v)
        return str(v).strip()

    @field_validator("contre_hypothese_pedagogique", mode="before")
    def sanitize_contre_hypothese(cls, v):
        if isinstance(v, dict):
            return v.get("question") or v.get("hypothese") or str(v)
        return str(v).strip()

    @field_validator("limites_analyse", mode="before")
    def format_limites(cls, v):
        if isinstance(v, list):
            return "\n".join(f"- {item}" for item in v)
        if isinstance(v, dict):
            return "\n".join(f"- {k}: {val}" for k, val in v.items())
        return str(v).strip()

    @field_validator("deconstruction_logique", mode="before")
    def sanitize_deconstruction(cls, v):
        if isinstance(v, list):
            formatted = []
            for item in v:
                if isinstance(item, dict):
                    fid = item.get("fallacy_id")
                    nom = item.get("nom") or item.get("faille") or item.get("piege") or "Faille logique possible"
                    prefix = f"[{fid}] " if fid and fid in VALID_FALLACY_IDS else ""
                    citation = item.get("citation") or item.get("passage_cite") or ""
                    explication = item.get("explication") or item.get("description") or ""
                    if citation:
                        formatted.append(f"**{prefix}{nom}** : « *{citation}* » — {explication}")
                    else:
                        formatted.append(f"**{prefix}{nom}** : {explication}")
                else:
                    formatted.append(str(item))
            return "\n".join(f"- {line}" for line in formatted)
        return str(v).strip()

    @field_validator("verification_donnees_factuelles", mode="before")
    def sanitize_donnees(cls, v):
        if isinstance(v, list):
            formatted = []
            for item in v:
                if isinstance(item, dict):
                    chiffre_texte = item.get("chiffre_texte") or item.get("chiffre") or ""
                    chiffre_officiel = item.get("chiffre_officiel")
                    verdict_clair = item.get("verdict_clair")
                    source = item.get("source") or "Banque Mondiale & Insee"
                    
                    if item.get("type_verification") == "comparaison_disponible" and chiffre_officiel and chiffre_officiel != "N/A":
                        formatted.append(
                            f"📊 Chiffre avancé dans le texte : {chiffre_texte}\n"
                            f"🏛️ Réalité officielle mesurée : {chiffre_officiel}\n"
                            f"⚖️ Constat : {verdict_clair}\n"
                            f"📚 Source : {source}"
                        )
                    elif verdict_clair:
                        formatted.append(f"ℹ️ {verdict_clair}")
                    elif item.get("analyse"):
                        formatted.append(f"• {item.get('analyse')}")
                    else:
                        formatted.append(f"• Chiffre : {chiffre_texte} ({source})")
                else:
                    formatted.append(str(item))
            return "\n\n".join(formatted)
        return str(v).strip()

# Alias pour rétro-compatibilité
PedagogicalResponse = ArgumentAnalysisResponse
