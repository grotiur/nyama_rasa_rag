"""Compréhension du français oral, des SMS et de l'argot d'Afrique, surtout du Cameroun."""
import re
from typing import List, Tuple

# Phrases d'abord, des plus longues aux plus courtes.
PHRASES: List[Tuple[str, str]] = [
    ("je veux voir comment ca marche", "je veux une démo"),
    ("je veux voir comment ça marche", "je veux une démo"),
    ("faites moi voir comment ca marche", "je veux une démo"),
    ("faites-moi voir comment ça marche", "je veux une démo"),
    ("montre moi comment ca marche", "je veux une démo"),
    ("montre-moi comment ça marche", "je veux une démo"),
    ("how much e cost", "combien ça coûte"),
    ("how much it cost", "combien ça coûte"),
    ("wetin nyama dey do", "qu'est-ce que nyama fait"),
    ("wetin be nyama", "c'est quoi nyama"),
    ("i wan create account", "je veux créer un compte"),
    ("i wan demo", "je veux une démo"),
    ("i wan know", "je veux savoir"),
    ("una get demo", "avez-vous une démo"),
    ("le prix c'est how", "le prix c'est combien"),
    ("le prix cest how", "le prix c'est combien"),
    ("c'est how much", "c'est combien"),
    ("cest how much", "c'est combien"),
    ("votre travail c'est quoi", "quels sont vos services"),
    ("votre travail cest quoi", "quels sont vos services"),
    ("vous faites quoi", "quels sont vos services"),
    ("vs faites quoi", "quels sont vos services"),
    ("nyama fait quoi", "c'est quoi nyama"),
    ("nyama c koi", "c'est quoi nyama"),
    ("nyama c'est koi", "c'est quoi nyama"),
    ("c'est koi nyama", "c'est quoi nyama"),
    ("je go m'inscrire", "je vais m'inscrire"),
    ("je go minscrire", "je vais m'inscrire"),
    ("ouvrir un compte", "ouvrir un compte"),
    ("ouvrir compte", "ouvrir un compte"),
    ("l'abo", "l'abonnement"),
    ("l abo", "l'abonnement"),
    ("créer compte", "créer un compte"),
    ("creer compte", "créer un compte"),
    ("orange money", "mobile money"),
    ("mtn money", "mobile money"),
    ("mtn momo", "mobile money"),
    ("mo mo", "mobile money"),
    ("mobile momo", "mobile money"),
    ("on dit quoi", "bonjour"),
    ("on dit qw", "bonjour"),
    ("ça dit quoi", "bonjour"),
    ("ca dit quoi", "bonjour"),
    ("sa dit quoi", "bonjour"),
    ("how far", "bonjour"),
    ("c'est comment", "comment"),
    ("cest comment", "comment"),
    ("c'est how", "combien"),
    ("cest how", "combien"),
    ("c combien", "combien"),
    ("c'est combien", "combien"),
    ("c koi", "c'est quoi"),
    ("c'est koi", "c'est quoi"),
    ("cest koi", "c'est quoi"),
    ("je go", "je vais"),
    ("j'y go", "je vais"),
    ("i wan", "je veux"),
    ("i want know", "je veux savoir"),
    ("i dey", "je suis"),
    ("wetin be", "c'est quoi"),
    ("wetin", "quoi"),
    ("una get", "avez-vous"),
    ("una dey", "vous avez"),
    ("abeg", "s'il vous plaît"),
    ("je veux tester", "je veux une démo"),
    ("faites moi voir", "je veux une démo"),
    ("faites-moi voir", "je veux une démo"),
    ("montre moi", "montrez-moi"),
    ("l'appli", "la plateforme"),
    ("le shop", "la boutique"),
]

TOKENS = {
    "slt": "salut",
    "bjr": "bonjour",
    "bsr": "bonsoir",
    "cc": "coucou",
    "wesh": "salut",
    "yo": "salut",
    "mrc": "merci",
    "mci": "merci",
    "mr6": "merci",
    "stp": "svp",
    "stpp": "svp",
    "a+": "au revoir",
    "alp": "à plus",
    "pk": "pourquoi",
    "pq": "pourquoi",
    "pkoi": "pourquoi",
    "pck": "parce que",
    "pcq": "parce que",
    "paske": "parce que",
    "pask": "parce que",
    "cmt": "comment",
    "komen": "comment",
    "kom": "comment",
    "cb": "combien",
    "cbm": "combien",
    "cmb": "combien",
    "koi": "quoi",
    "kwa": "quoi",
    "bcp": "beaucoup",
    "tjs": "toujours",
    "tjrs": "toujours",
    "mtn": "maintenant",
    "mnt": "maintenant",
    "ajd": "aujourd'hui",
    "auj": "aujourd'hui",
    "vs": "vous",
    "dsl": "désolé",
    "jveux": "je veux",
    "jveu": "je veux",
    "vx": "veux",
    "ki": "qui",
    "pr": "pour",
    "ds": "dans",
    "tt": "tout",
    "tte": "toute",
    "mm": "même",
    "qd": "quand",
    "msg": "message",
    "tel": "téléphone",
    "num": "numéro",
    "adr": "adresse",
    "rdv": "rendez-vous",
    "appli": "plateforme",
    "app": "plateforme",
    "abo": "abonnement",
    "momo": "mobile money",
    "om": "mobile money",
    "resto": "restaurant",
    "restau": "restaurant",
    "quincaille": "quincaillerie",
    "pharma": "pharmacie",
    "watsap": "whatsapp",
    "watsapp": "whatsapp",
    "wtsp": "whatsapp",
    "notif": "notification",
    "notifs": "notifications",
    "resa": "réservation",
    "résa": "réservation",
    "doh": "prix",
    "tarif": "tarifs",
    "forfe": "forfait",
    "marchandise": "stock",
    "marchandises": "stock",
}

ADDRESS = {
    "chef",
    "boss",
    "patron",
    "frère",
    "frere",
    "frérot",
    "frerot",
    "mola",
    "bro",
}

WHOLE_MESSAGES = {
    "how far": "bonjour",
    "how far na": "bonjour",
    "on dit quoi": "bonjour",
    "ça dit quoi": "bonjour",
    "ca dit quoi": "bonjour",
    "sa dit quoi": "bonjour",
    "ça va": "bonjour",
    "ca va": "bonjour",
    "cv": "bonjour",
    "slt": "salut",
    "bjr": "bonjour",
    "mrc": "merci",
    "a+": "au revoir",
    "je go": "au revoir",
    "on se capte": "au revoir",
    "à toute": "au revoir",
    "a toute": "au revoir",
}

_WORD = re.compile(r"[a-zA-Zàâäéèêëïîôùûüçœæ0-9+']+", re.IGNORECASE)
_PHRASES = sorted(PHRASES, key=lambda item: len(item[0]), reverse=True)


def _clean(text: str) -> str:
    cleaned = (text or "").strip().lower().replace("’", "'").replace("`", "'")
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def normalize_user_text(text: str) -> str:
    raw = _clean(text)
    if not raw:
        return ""
    bare = raw.strip(" ?!.,;:")
    if bare in WHOLE_MESSAGES:
        return WHOLE_MESSAGES[bare]
    for source, target in _PHRASES:
        raw = re.sub(rf"(?<!\w){re.escape(source)}(?!\w)", target, raw)
    words = []
    for token in _WORD.findall(raw):
        mapped = TOKENS.get(token, token)
        if mapped in ADDRESS:
            continue
        words.extend(mapped.split())
    return " ".join(words).strip() or _clean(text)
