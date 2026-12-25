import re
from typing import Dict, Optional

INDUSTRY_PATTERNS = (
    ("restaurant", re.compile(r"\b(restaurants?|restaurateur|maquis|resto|restau)\b", re.IGNORECASE)),
    ("pharmacie", re.compile(r"\b(pharmac(?:ie|ies|y)|officine|pharma)\b", re.IGNORECASE)),
    (
        "quincaillerie",
        re.compile(r"\b(quincailler(?:ie|ies)|quincaille|hardware(?: store)?)\b", re.IGNORECASE),
    ),
    (
        "agence",
        re.compile(r"\b(agence(?:s)? de voyages?|travel agency|agences?)\b", re.IGNORECASE),
    ),
    ("boulangerie", re.compile(r"\b(boulangeries?|bakery|bakeries)\b", re.IGNORECASE)),
    ("optique", re.compile(r"\b(optiques?|optical)\b", re.IGNORECASE)),
    ("librairie", re.compile(r"\b(librairies?|bookshops?|bookstore)\b", re.IGNORECASE)),
    ("fleuriste", re.compile(r"\b(fleuristes?|florists?)\b", re.IGNORECASE)),
    ("cave", re.compile(r"\b(caves? à vins?|wine cellars?)\b", re.IGNORECASE)),
    (
        "commerce",
        re.compile(r"\b(commerces?|boutiques?|retail|magasin|shop)\b", re.IGNORECASE),
    ),
)

INDUSTRY_LABELS = {
    "fr": {
        "restaurant": "restaurant",
        "pharmacie": "pharmacie",
        "quincaillerie": "quincaillerie",
        "agence": "agence de voyages",
        "boulangerie": "boulangerie",
        "optique": "optique",
        "librairie": "librairie",
        "fleuriste": "fleuriste",
        "cave": "cave à vins",
        "commerce": "commerce",
    },
    "en": {
        "restaurant": "restaurant",
        "pharmacie": "pharmacy",
        "quincaillerie": "hardware store",
        "agence": "travel agency",
        "boulangerie": "bakery",
        "optique": "optical shop",
        "librairie": "bookshop",
        "fleuriste": "florist",
        "cave": "wine cellar",
        "commerce": "retail shop",
    },
}

ACCOUNT_YES = re.compile(
    r"\b(j['’]ai (déjà |deja )?(un )?compte|déjà client|deja client|je suis (déjà |deja )?client|"
    r"already have an account|i am a customer|i'm a customer|yes i have|"
    r"oui[, ]+j['’]ai|compte existant)\b",
    re.IGNORECASE,
)
ACCOUNT_NO = re.compile(
    r"\b(pas encore( de compte)?|aucun compte|je n['’]ai pas( encore)?( de)? compte|"
    r"no account|don'?t have an account|not yet|je découvre|je decouvre|"
    r"nouveau|nouvelle|first time|pas de compte)\b",
    re.IGNORECASE,
)
SHORT_YES = re.compile(
    r"^\s*(oui|yes|ouais|yep|déjà|deja|absolument|grave|carrément|carrement)\b",
    re.IGNORECASE,
)
SHORT_NO = re.compile(r"^\s*(non|no|nope|pas encore|not yet)\b", re.IGNORECASE)

INDUSTRY_QUERY = {
    "restaurant": "restaurant réservations menu commandes",
    "pharmacie": "pharmacie catalogue médicaments caisse",
    "quincaillerie": "quincaillerie stock ventes fournisseurs",
    "agence": "agence de voyages réservations dossiers",
    "boulangerie": "boulangerie catalogue caisse",
    "optique": "optique catalogue caisse",
    "librairie": "librairie catalogue caisse",
    "fleuriste": "fleuriste catalogue caisse",
    "cave": "cave à vins catalogue caisse",
    "commerce": "commerce catalogue caisse stock",
}


def detect_industry(text: str) -> Optional[str]:
    raw = text or ""
    for name, pattern in INDUSTRY_PATTERNS:
        if pattern.search(raw):
            return name
    return None


def detect_account_status(text: str, awaiting: str = "") -> Optional[str]:
    raw = (text or "").strip()
    if not raw:
        return None
    if ACCOUNT_YES.search(raw):
        return "yes"
    if ACCOUNT_NO.search(raw):
        return "no"
    if awaiting == "account":
        if SHORT_YES.search(raw) and len(raw.split()) <= 6:
            return "yes"
        if SHORT_NO.search(raw) and len(raw.split()) <= 6:
            return "no"
    return None


def industry_label(industry: str, language: str) -> str:
    pack = INDUSTRY_LABELS.get(language) or INDUSTRY_LABELS["fr"]
    return pack.get(industry, industry)


def empty_profile() -> Dict[str, str]:
    return {
        "industry": "",
        "has_account": "",
        "awaiting": "",
        "asked_industry": "",
        "asked_account": "",
    }


def update_profile(text: str, profile: Dict[str, str]) -> Dict[str, str]:
    updated = dict(profile)
    industry = detect_industry(text)
    if industry:
        updated["industry"] = industry
        if updated.get("awaiting") == "industry":
            updated["awaiting"] = ""
    account = detect_account_status(text, awaiting=updated.get("awaiting") or "")
    if account:
        updated["has_account"] = account
        if updated.get("awaiting") == "account":
            updated["awaiting"] = ""
    return updated


def is_profile_answer(text: str, awaiting: str) -> bool:
    raw = (text or "").strip()
    if not awaiting or not raw:
        return False
    if "?" in raw and len(raw.split()) >= 4:
        return False
    if awaiting == "account":
        return detect_account_status(raw, awaiting="account") is not None
    if awaiting == "industry":
        return detect_industry(raw) is not None and len(raw.split()) <= 10
    return False
