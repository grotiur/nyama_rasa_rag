import re
from typing import Optional

FR_HINTS = {
    "bonjour",
    "salut",
    "bonsoir",
    "coucou",
    "merci",
    "au",
    "revoir",
    "quoi",
    "comment",
    "cest",
    "c'est",
    "quest",
    "qu'est",
    "quel",
    "quelle",
    "quels",
    "quelles",
    "estce",
    "est-ce",
    "pour",
    "avec",
    "dans",
    "une",
    "des",
    "les",
    "sur",
    "plateforme",
    "forfait",
    "abonnements",
    "abonnement",
    "caisse",
    "facture",
    "factures",
    "stock",
    "peux",
    "puis",
    "je",
    "tu",
    "vous",
    "nous",
    "oui",
    "non",
    "svp",
    "s'il",
    "présente",
    "presente",
    "tarifs",
    "métier",
    "metier",
    "aide",
    "contactez",
    "où",
    "ou",
    "slt",
    "bjr",
    "mrc",
    "chef",
    "frère",
    "frere",
    "momo",
    "resto",
    "combien",
    "cb",
    "pk",
    "cmt",
    "koi",
    "wesh",
    "mboa",
    "cameroun",
    "douala",
    "yaounde",
    "yaoundé",
}

EN_HINTS = {
    "hello",
    "hi",
    "hey",
    "thanks",
    "thank",
    "bye",
    "goodbye",
    "what",
    "how",
    "is",
    "are",
    "the",
    "a",
    "an",
    "please",
    "can",
    "could",
    "would",
    "pricing",
    "price",
    "plan",
    "plans",
    "subscription",
    "inventory",
    "invoice",
    "invoices",
    "support",
    "where",
    "when",
    "why",
    "who",
    "which",
    "does",
    "do",
    "i",
    "you",
    "we",
    "my",
    "your",
    "this",
    "that",
    "help",
    "contact",
    "about",
    "features",
    "modules",
}

_TOKEN = re.compile(r"[a-zA-Zàâäéèêëïîôùûüçœæ']+", re.IGNORECASE)


def normalize_lang(value: Optional[str], fallback: str = "fr") -> str:
    lang = (value or "").strip().lower()
    if lang.startswith("en"):
        return "en"
    if lang.startswith("fr"):
        return "fr"
    return fallback if fallback in {"fr", "en"} else "fr"


def detect_language(text: str, fallback: str = "fr") -> str:
    fallback = normalize_lang(fallback)
    raw = (text or "").strip().lower()
    if not raw:
        return fallback
    if re.search(r"[àâäéèêëïîôùûüçœæ]", raw):
        return "fr"
    tokens = [t.lower() for t in _TOKEN.findall(raw)]
    fr = sum(1 for t in tokens if t in FR_HINTS)
    en = sum(1 for t in tokens if t in EN_HINTS)
    if en > fr:
        return "en"
    if fr > en:
        return "fr"
    return fallback
