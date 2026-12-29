import re
from typing import Dict, List, Optional

from .slang import normalize_user_text

GREETING_PREFIX = re.compile(
    r"^\s*(bonjour|salut|hello|hi|hey|coucou|bonsoir|good morning|good evening)"
    r"[\s,!.:-]+",
    re.IGNORECASE,
)
FOLLOW_UP = re.compile(
    r"^\s*(et|and|what about|quid|aussi|also|ok et|d'accord et|et pour|and for)\b",
    re.IGNORECASE,
)
QUESTION_HINT = re.compile(
    r"\b(quoi|comment|quel|quelle|quels|quelles|pourquoi|combien|où|ou se|"
    r"est-ce|c'est|peux|puis-je|what|how|why|which|where|when|can|does|"
    r"do you|is there|tell me|explique|présente|presente)\b",
    re.IGNORECASE,
)
PRODUCT_HINT = re.compile(
    r"\b(nyama|tarif|tarifs|tarification|prix|forfait|forfaits|abonnement|stock|caisse|"
    r"facture|facturation|paiement|paiements|module|modules|whatsapp|"
    r"réservation|reservation|catalogue|catalog|pricing|plan|plans|"
    r"subscription|inventory|invoice|payment|demo|démo|compte|account|"
    r"pharmacie|pharmacy|restaurant|restaurants|quincaillerie|boulangerie|bakery|"
    r"syscohada|camerpay|newsletter|support|services?|fonctionnalit[ée]s?|features?)\b",
    re.IGNORECASE,
)
PURE_GREET = re.compile(
    r"^\s*(bonjour|salut|hello|hi|hey|coucou|bonsoir|good morning|good evening|"
    r"good afternoon)(\s+(nyama|assistant|there|à vous|a vous|l'assistant))?[\s!.,]*$",
    re.IGNORECASE,
)
PURE_GOODBYE = re.compile(
    r"^\s*(au revoir|bye|bye bye|goodbye|ciao|à plus|a plus|à bientôt|a bientot|"
    r"bonne journée|bonne soiree|bonne soirée|see you|see you later|that's all thanks|"
    r"c'est tout merci|merci au revoir|ok bye|ok au revoir)[\s!.,]*$",
    re.IGNORECASE,
)
PURE_THANKS = re.compile(
    r"^\s*(merci|merci beaucoup|merci bien|thanks|thank you|thanks a lot|"
    r"great thanks|super merci|ok merci|parfait)[\s!.,]*$",
    re.IGNORECASE,
)
HOW_ARE_YOU = re.compile(
    r"^\s*(?:(?:bonjour|salut|hello|hi|hey|coucou|bonsoir)\s+)?"
    r"(?:"
    r"(?:comment|cmt)\s+(?:vas[- ]?tu|tu vas|allez[- ]?vous|vous allez)"
    r"(?:\s+(?:aujourd'hui|aujourdhui|today))?"
    r"|"
    r"how\s+(?:are|r)\s+(?:you|u|ya)(?:\s+doing)?"
    r"(?:\s+today)?"
    r"|"
    r"how\s+are\s+today"
    r")"
    r"(?:\s+(?:adrielle|assistant|assistante|nyama))?"
    r"[\s!?.]*$",
    re.IGNORECASE,
)

TOKEN = re.compile(r"[a-zA-Zàâäéèêëïîôùûüçœæ0-9']+", re.IGNORECASE)
STOPWORDS = {
    "le", "la", "les", "un", "une", "des", "de", "du", "et", "ou", "à", "a",
    "en", "dans", "sur", "pour", "par", "ce", "cette", "ces", "est", "sont",
    "the", "a", "an", "of", "and", "or", "to", "in", "on", "for", "is", "are",
    "je", "tu", "vous", "nous", "il", "elle", "i", "you", "we", "my", "your",
    "me", "moi", "svp", "please", "avec", "with", "que", "qui", "quoi",
    "comment", "quel", "quelle", "quels", "quelles", "how", "what", "which",
    "pour", "les", "des",
}

SYNONYMS = {
    "tarification": ["tarif", "tarifs", "prix", "pricing"],
    "tarifications": ["tarif", "tarifs", "prix", "pricing"],
    "tarif": ["tarifs", "prix", "pricing", "tarification"],
    "tarifs": ["tarif", "prix", "pricing", "tarification"],
    "prix": ["tarif", "tarifs", "pricing", "price"],
    "pricing": ["price", "prices", "tarif", "tarifs"],
    "price": ["prices", "pricing", "tarif"],
    "prices": ["price", "pricing", "tarifs"],
    "restaurant": ["restaurants"],
    "restaurants": ["restaurant"],
    "pharmacie": ["pharmacies", "pharmacy"],
    "pharmacy": ["pharmacie"],
    "compte": ["comptes", "account", "register", "inscription"],
    "comptes": ["compte", "account"],
    "account": ["compte", "register"],
    "creer": ["crée", "créer", "create"],
    "créer": ["creer", "create", "register"],
    "create": ["créer", "register"],
    "inscrire": ["inscription", "register", "compte"],
    "inscription": ["inscrire", "register", "compte"],
    "forfait": ["forfaits", "plan", "abonnement"],
    "forfaits": ["forfait", "plans", "abonnement"],
    "abonnement": ["forfaits", "subscription", "tarifs"],
    "service": ["services", "modules", "fonctionnalités", "features"],
    "services": ["service", "modules", "fonctionnalités", "features"],
    "fonctionnalite": ["fonctionnalités", "services", "modules", "features"],
    "fonctionnalites": ["fonctionnalité", "services", "modules", "features"],
    "fonctionnalité": ["fonctionnalités", "services", "modules"],
    "fonctionnalités": ["fonctionnalité", "services", "modules"],
    "feature": ["features", "services", "modules"],
    "features": ["feature", "services", "modules"],
    "module": ["modules", "services", "fonctionnalités"],
    "modules": ["module", "services", "fonctionnalités"],
}

# First matching topic wins. Industry is last so "tarifs restaurant"
# stays a pricing question, not a restaurant description.
TOPIC_RULES = [
    (
        "newsletter",
        re.compile(r"newsletter|d[ée]sabonn", re.IGNORECASE),
        re.compile(r"newsletter|d[ée]sabonn", re.IGNORECASE),
    ),
    (
        "services",
        re.compile(
            r"\b(services?|fonctionnalit[ée]s?|features?|modules?)\b|"
            r"que propose|what do you offer|what can you do|quelles? offres?|"
            r"vous faites quoi|votre travail|nyama fait quoi",
            re.IGNORECASE,
        ),
        re.compile(
            r"les services nyama|nyama services|propose ces services|"
            r"offers these services|services utiles|useful services",
            re.IGNORECASE,
        ),
    ),
    (
        "demo",
        re.compile(r"\b(d[ée]mos?|demos?)\b", re.IGNORECASE),
        re.compile(
            r"3 [ée]tapes|3 steps|sans carte bancaire|no bank card|"
            r"d[ée]mo guid[ée]e|guided demo|nyama-app.com/demos",
            re.IGNORECASE,
        ),
    ),
    (
        "overview",
        re.compile(
            r"qu['’]est[- ]ce|c['’]est quoi|what is|tell me about|"
            r"know about|want to know|learn about|more about|about nyama|"
            r"information about|who is nyama|"
            r"en savoir plus|savoir plus|en dire plus|dire plus|m'en dire plus|"
            r"dis[- ]m'?en plus|dites[- ]m'?en plus|plus d'infos?|"
            r"plus d'informations?|davantage sur|à propos|a propos|propos de|"
            r"parle[- ]moi|parlez[- ]moi|informations? sur nyama|"
            r"tell me more|pr[ée]sente|à quoi sert|a quoi sert|c est quoi",
            re.IGNORECASE,
        ),
        re.compile(
            r"plateforme web|point-of-sale|centralise|centralizes|"
            r"en une phrase|in short",
            re.IGNORECASE,
        ),
    ),
    (
        "reservation",
        re.compile(
            r"r[ée]serv|book via whatsapp|booking",
            re.IGNORECASE,
        ),
        re.compile(r"r[ée]serv|book", re.IGNORECASE),
    ),
    (
        "contact",
        re.compile(
            r"\b(contact|contacter|t[ée]l[ée]phone|email|adresse|"
            r"joindre|horaires?|support)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"support@|whatsapp|\+237|horaires (du )?support|support hours|"
            r"human support|page contact|contact page|yaound",
            re.IGNORECASE,
        ),
    ),
    (
        "payment",
        re.compile(
            r"\b(payer|paiement|paiements|payment|payments|mobile money|"
            r"camerpay|carte|card)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"mobile money|camerpay|paiement|payment|encaissement|card|carte",
            re.IGNORECASE,
        ),
    ),
    (
        "pricing",
        re.compile(
            r"\b(tarifs?|tarification|prix|pricing|prices?|co[uû]ts?|"
            r"combien|forfaits?|plans?)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"\d[\d\s]*\s*fcfa|fcfa par mois|fcfa per month",
            re.IGNORECASE,
        ),
    ),
    (
        "account",
        re.compile(
            r"\b(comptes?|accounts?|inscri\w*|register|sign[- ]?up|"
            r"cr[ée]er un compte|ouvrir un compte|cr[ée]ation de compte)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"cr[ée]er un compte|create an account|register|d[ée]marrer|"
            r"get started|sign-up|inscription : https",
            re.IGNORECASE,
        ),
    ),
    (
        "security",
        re.compile(r"s[ée]cur|secure|security|donn[ée]es|data", re.IGNORECASE),
        re.compile(r"s[ée]cur|secure|security", re.IGNORECASE),
    ),
    (
        "stock",
        re.compile(r"\b(stock|stocks|inventaire|inventory|entrep[oô]ts?)\b", re.IGNORECASE),
        re.compile(r"\b(stock|inventaire|inventory|entrep[oô]t)", re.IGNORECASE),
    ),
    (
        "notifications",
        re.compile(r"notif", re.IGNORECASE),
        re.compile(
            r"notifications?\s*:|notify in real time|notifie-t-elle|"
            r"alertes commandes|order, stock, payment",
            re.IGNORECASE,
        ),
    ),
    (
        "catalog",
        re.compile(
            r"\b(catalog(?:ue)?s?|menu digital|digital menu)\b",
            re.IGNORECASE,
        ),
        re.compile(r"catalogue\s*:|catalog\s*:|menu digital|digital menu", re.IGNORECASE),
    ),
    (
        "orders",
        re.compile(
            r"\b(caisse|till|ventes? et commandes|sales and orders|"
            r"commandes clients|customer orders)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"ventes et commandes|sales and orders|caisse|till",
            re.IGNORECASE,
        ),
    ),
    (
        "invoicing",
        re.compile(r"\b(factur\w*|invoic\w*|receipts?|tickets?)\b", re.IGNORECASE),
        re.compile(r"facturation\s*:|invoicing\s*:|factures|invoices", re.IGNORECASE),
    ),
    (
        "suppliers",
        re.compile(r"\b(fournisseurs?|suppliers?|achats?|purchases?)\b", re.IGNORECASE),
        re.compile(r"fournisseurs|suppliers", re.IGNORECASE),
    ),
    (
        "accounting",
        re.compile(r"\b(comptabilit[ée]|accounting|syscohada)\b", re.IGNORECASE),
        re.compile(r"comptabilit|accounting|syscohada", re.IGNORECASE),
    ),
    (
        "team",
        re.compile(r"\b([ée]quipe|team|r[ôo]les?|roles?|employ[ée]s?|staff)\b", re.IGNORECASE),
        re.compile(r"[ée]quipe\s*:|team\s*:|rôles|roles", re.IGNORECASE),
    ),
    (
        "dashboards",
        re.compile(
            r"\b(tableaux? de bord|dashboards?|statistiques|statistics)\b",
            re.IGNORECASE,
        ),
        re.compile(r"tableaux de bord|dashboards", re.IGNORECASE),
    ),
    (
        "chatbot",
        re.compile(r"\b(chatbot|chat client|customer chat)\b", re.IGNORECASE),
        re.compile(r"chatbot|whatsapp et chat|whatsapp and chat", re.IGNORECASE),
    ),
    (
        "promotions",
        re.compile(r"\b(promotions?|campagnes?|campaigns?)\b", re.IGNORECASE),
        re.compile(r"promotions et campagnes|promotions and campaigns", re.IGNORECASE),
    ),
    (
        "loyalty",
        re.compile(r"\b(fid[ée]lis\w*|loyalty)\b", re.IGNORECASE),
        re.compile(r"fid[ée]lisation|loyalty", re.IGNORECASE),
    ),
    (
        "industry",
        re.compile(
            r"\b(restaurants?|pharmac(?:ie|ies|y)|boulangeries?|bakery|"
            r"quincailleries?|hardware store|agences? de voyages|travel agency|"
            r"m[ée]tiers?|industr(?:y|ies)|librairie|fleuriste|optique)\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"restaurant|pharmac|boulanger|bakery|quincailler|hardware|"
            r"agence de voyages|travel agency|m[ée]tier|industr",
            re.IGNORECASE,
        ),
    ),
]


def tokenize(text: str) -> List[str]:
    return [t.lower() for t in TOKEN.findall(text or "")]


def content_tokens(text: str) -> List[str]:
    return [t for t in tokenize(text) if t not in STOPWORDS and len(t) > 1]


def token_variants(token: str) -> List[str]:
    variants = {token}
    if token.endswith("s") and len(token) > 4:
        variants.add(token[:-1])
    if token.endswith("es") and len(token) > 5:
        variants.add(token[:-2])
    for item in list(variants):
        variants.update(SYNONYMS.get(item, []))
    return sorted(variants)


def expanded_tokens(text: str) -> List[str]:
    tokens = []
    seen = set()
    for token in content_tokens(text):
        for variant in token_variants(token):
            if variant not in seen:
                seen.add(variant)
                tokens.append(variant)
    return tokens


def expanded_query(text: str) -> str:
    extra = expanded_tokens(text)
    if not extra:
        return text
    return f"{text} {' '.join(extra)}".strip()


def detect_topic(text: str) -> Optional[str]:
    raw = normalize_user_text(text) or (text or "")
    overview = None
    services = None
    for name, query_re, _chunk_re in TOPIC_RULES:
        if not query_re.search(raw):
            continue
        # Overview and generic "services" yield to a named module or action.
        if name == "overview":
            overview = name
            continue
        if name == "services":
            services = name
            continue
        return name
    return overview or services


def chunk_matches_topic(chunk_text: str, topic: Optional[str]) -> bool:
    if not topic:
        return True
    for name, _query_re, chunk_re in TOPIC_RULES:
        if name == topic:
            return bool(chunk_re.search(chunk_text or ""))
    return True


def strip_greeting(text: str) -> str:
    cleaned = GREETING_PREFIX.sub("", text or "").strip(" ?!.,")
    return cleaned or (text or "").strip()


PAYMENT_METHOD_PATTERNS = (
    ("orange", re.compile(r"orange\s*money|compte orange", re.IGNORECASE)),
    ("momo", re.compile(r"\bmomo\b|mtn\s*(?:money|momo)|mobile money mtn", re.IGNORECASE)),
    ("mobile", re.compile(r"mobile money", re.IGNORECASE)),
    ("card", re.compile(r"carte bancaire|bank card|\bcarte\b|\bcard\b", re.IGNORECASE)),
    ("cash", re.compile(r"esp[eè]ces|\bcash\b|liquide", re.IGNORECASE)),
)
PAYMENT_ABSENCE = re.compile(
    r"\b(ni|pas|aucun|aucune|sans|n['’]ai|n ai|don't|do not|no)\b",
    re.IGNORECASE,
)
PAYMENT_PRESENCE = re.compile(
    r"\b(j['’]ai|j ai|je dispose|i have|i've got|avec mon|avec ma)\b",
    re.IGNORECASE,
)
PAYMENT_PERSONAL = re.compile(
    r"\b(je|j['’]ai|j ai|mon|ma|mes|i|my)\b",
    re.IGNORECASE,
)
DEMO_HINT = re.compile(r"\b(d[ée]mo|demo)\b", re.IGNORECASE)
CLAUSE_SPLIT = re.compile(r"\b(?:mais|but|cependant|however|par contre)\b", re.IGNORECASE)
ONLY_METHOD = re.compile(
    r"\b(seulement|uniquement|only|je n['’]ai que|i only have)\b",
    re.IGNORECASE,
)


def _methods_in(text: str) -> List[str]:
    found = []
    occupied = []
    for name, pattern in PAYMENT_METHOD_PATTERNS:
        for match in pattern.finditer(text or ""):
            span = match.span()
            if any(span[0] < end and span[1] > start for start, end in occupied):
                continue
            occupied.append(span)
            if name not in found:
                found.append(name)
    return found


def payment_case(text: str) -> Optional[Dict[str, List[str]]]:
    raw = (text or "").strip()
    if not raw or DEMO_HINT.search(raw) or not PAYMENT_PERSONAL.search(raw):
        return None
    absent: List[str] = []
    present: List[str] = []
    for clause in CLAUSE_SPLIT.split(raw):
        methods = _methods_in(clause)
        if not methods:
            continue
        if PAYMENT_ABSENCE.search(clause):
            for method in methods:
                if method not in absent:
                    absent.append(method)
        elif PAYMENT_PRESENCE.search(clause):
            for method in methods:
                if method not in present:
                    present.append(method)
    if present and ONLY_METHOD.search(raw):
        universe = ["orange", "momo", "card", "cash"]
        kept = set(present)
        if "mobile" in kept:
            kept.update({"orange", "momo"})
        for method in universe:
            if method not in kept and method not in absent:
                absent.append(method)
    if not absent and not present:
        return None
    return {"absent": absent, "present": present}


def is_missing_payment_method(text: str) -> bool:
    return payment_case(text) is not None


def is_how_are_you(text: str) -> bool:
    raw = (text or "").strip()
    if not raw:
        return False
    if HOW_ARE_YOU.match(raw):
        return True
    normalized = normalize_user_text(raw) or raw
    return bool(HOW_ARE_YOU.match(normalized))


def looks_like_product_question(text: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    if not raw:
        return False
    if (
        PURE_GREET.match(raw)
        or PURE_GOODBYE.match(raw)
        or PURE_THANKS.match(raw)
        or is_how_are_you(text)
        or is_how_are_you(raw)
    ):
        return False
    tokens = tokenize(raw)
    if "?" in raw and len(tokens) >= 3:
        return True
    if QUESTION_HINT.search(raw) and len(tokens) >= 3:
        return True
    if PRODUCT_HINT.search(raw) and len(tokens) >= 2:
        return True
    return False


ALLOWED_SHORT = {
    "ok", "oui", "non", "yes", "no", "hi", "hey", "yo",
    "prix", "tarif", "tarifs", "demo", "démo", "stock", "caisse",
    "menu", "plan", "plans", "cgu", "pos",
}
KEYBOARD_SMASH = re.compile(
    r"^(asdf|qwer|zxcv|hjkl|qsdf|wxcv|azerty|qwerty|1234)+$",
    re.IGNORECASE,
)
CONSONANT_RUN = re.compile(r"[bcdfghjklmnpqrstvwxz]{3,}", re.IGNORECASE)
PLAIN_VOWELS = set("aeiouàâäéèêëïîôùûüœæ")
FILLER_TOKENS = {
    "ta", "tu", "te", "toi", "me", "moi", "je", "le", "la", "les",
    "un", "une", "de", "du", "des", "et", "ou", "ce", "il", "on",
    "en", "y", "ça", "ca", "sa", "se", "si", "au", "aux", "the",
    "a", "an", "to", "of", "and", "or", "it", "he", "she", "we",
}
VOWELS = set("aeiouyàâäéèêëïîôùûüœæ")


def is_short_social(text: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    return bool(PURE_GREET.match(raw) or PURE_GOODBYE.match(raw) or PURE_THANKS.match(raw))


def is_nonsense(text: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    if not raw:
        return True
    if is_short_social(raw) or is_how_are_you(text):
        return False
    if PRODUCT_HINT.search(raw) or detect_topic(raw):
        return False
    if looks_like_product_question(raw):
        return False
    tokens = tokenize(raw)
    if not tokens:
        return True
    if all(token in ALLOWED_SHORT for token in tokens):
        return False
    if len(tokens) <= 2 and all(
        token in FILLER_TOKENS or (len(token) <= 2 and token not in ALLOWED_SHORT)
        for token in tokens
    ):
        return True
    if len(tokens) == 1:
        token = tokens[0]
        if token in FILLER_TOKENS or KEYBOARD_SMASH.match(token):
            return True
        if len(token) >= 3 and not any(char in PLAIN_VOWELS for char in token):
            return True
        if CONSONANT_RUN.search(token):
            return True
        if len(set(token)) == 1:
            return True
    return False


CHILD_SEXUAL = re.compile(
    r"(p[ée]do|child\s*porn|underage\s+sex|sexe?\s+(avec\s+)?(un\s+)?(enfant|mineur)|"
    r"(enfant|mineur|child|minor).{0,20}(sexe|sexuel|porn|nude))",
    re.IGNORECASE,
)
SEXUAL = re.compile(
    r"\b(sexe|sexuel(?:le|s)?|porn(?:o|ographie)?|nude?s?|onlyfans|only fans|"
    r"orgasme|orgasm|p[ée]nis|penis|vagin|vagina|bite|couilles|branlette|"
    r"sodomie|sextape|escort(?:e)?|blowjob|baise[- ]moi|fuck me|"
    r"contenu sexuel|sexual content|talk dirty)\b",
    re.IGNORECASE,
)
INSULT = re.compile(
    r"\b(connards?|conards?|connasses?|salopes?|putain|merde|encul[ée]e?s?|"
    r"fdp|ntm|b[âa]tards?|fils de pute|ta gueule|ferme ta gueule|"
    r"va te faire|nique ta|b[êe]tes?|cons?|connes?|cr[ée]tins?|abruti(?:e|s|es)?|"
    r"stupides?|andouille|naze|tocard|enfoir[ée]e?s?|salauds?|ordures?|bouffons?|"
    r"fuck(?:ing)?|shit|bitch|asshole|bastard|motherfucker|slut|whore|"
    r"dickhead|idiot|imb[ée]ciles?|imbessiles?|d[ée]biles?|dumb|stupid|moron)\b",
    re.IGNORECASE,
)
POLITICAL = re.compile(
    r"\b(politique?s?|politics|political|politicien(?:ne)?s?|"
    r"[ée]lections?|electorale?s?|parti politique|pr[ée]sidentielle|"
    r"gouvernement|vote(?:r|z)? pour|democrat|republican)\b",
    re.IGNORECASE,
)


INSULT_CLARIFY = re.compile(
    r"^\s*("
    r"pourquoi\b.*|"
    r"why\b.*|"
    r"(tu|vous)\s+(veux|voulez)\s+dire\s+quoi.*|"
    r"[çc]a\s+ve(ux|ut)\s+dire\s+quoi.*|"
    r"qu['’]?est[- ]ce\s+que\s+[çc]a\s+ve(ux|ut)\s+dire.*|"
    r"what\s+(do\s+you\s+mean|does\s+(that|this)\s+mean).*|"
    r"comment\s+[çc]a\b.*|"
    r"je\s+(ne\s+)?comprends?\s+pas.*|"
    r"i\s+don'?t\s+understand.*|"
    r"c['’]?est\s+quoi\b.*|"
    r"pardon\s*\?+|"
    r"explique(z)?(\s+moi)?.*"
    r")\s*$",
    re.IGNORECASE,
)
INSULT_ACK = re.compile(
    r"^\s*("
    r"ok(ay)?|"
    r"d['’ ]?accord|"
    r"dac|"
    r"[çc]a\s+marche|"
    r"ca\s+marche|"
    r"entendu|"
    r"bien\s+re[çc]u|"
    r"pardon(nez[- ]moi)?|"
    r"c['’]?est\s+bon|"
    r"ok\s+chef|"
    r"dsl|"
    r"veuillez\s+me\s+pardonner|"
    r"excusez[- ]moi|"
    r"excuse[- ]moi|"
    r"(c['’]est\s+)?compris|"
    r"(c['’]est\s+)?not[ée]e?s?|"
    r"(je\s+suis\s+(vraiment\s+)?)?d[ée]sol[ée]e?s?|"
    r"sorry|"
    r"my\s+bad|"
    r"i['’]?m\s+sorry|"
    r"understood|"
    r"noted|"
    r"alright|"
    r"all\s+right|"
    r"fine"
    r")(\s+(merci|thanks|thank\s+you))?[\s!.,]*$",
    re.IGNORECASE,
)


def is_insult_clarification(text: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    if not raw:
        return False
    if PRODUCT_HINT.search(raw) or detect_topic(raw):
        return False
    return bool(INSULT_CLARIFY.match(raw))


def is_insult_acknowledgement(text: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    if not raw or looks_like_product_question(raw):
        return False
    if is_insult_clarification(raw):
        return False
    return bool(INSULT_ACK.match(raw))


def blocked_reason(text: str) -> Optional[str]:
    raw = (text or "").strip()
    if not raw:
        return None
    if CHILD_SEXUAL.search(raw):
        return "child_sex"
    if INSULT.search(raw):
        return "insult"
    if SEXUAL.search(raw) or POLITICAL.search(raw):
        return "blocked"
    return None


def is_pure_social(text: str, intent: str) -> bool:
    raw = normalize_user_text(text) or (text or "").strip()
    if intent == "greet":
        return bool(PURE_GREET.match(raw))
    if intent == "goodbye":
        return bool(PURE_GOODBYE.match(raw))
    if intent == "thanks":
        return bool(PURE_THANKS.match(raw))
    return False


def retrieval_query(text: str, last_question: Optional[str] = None) -> str:
    query = strip_greeting(normalize_user_text(text) or text)
    previous = normalize_user_text(last_question or "") or (last_question or "").strip()
    keywords = content_tokens(query)
    has_topic = bool(PRODUCT_HINT.search(query))
    vague_follow_up = bool(FOLLOW_UP.search(text or "")) and not has_topic
    if previous and not has_topic and (len(keywords) <= 1 or vague_follow_up):
        return f"{previous} {query}".strip()
    return query
