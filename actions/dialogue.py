from typing import Dict, List, Optional

from .profile import industry_label
from .rag.generate import fallback_text


def industry_label_safe(industry: str, language: str) -> str:
    return industry_label(industry, language)

INDUSTRY_PITCH = {
    "fr": {
        "restaurant": (
            "Pour un restaurant, Nyama couvre les réservations, le menu digital, "
            "les commandes, le plan de salle et le suivi en cuisine."
        ),
        "pharmacie": (
            "Pour une pharmacie, Nyama aide à tenir le catalogue de médicaments, "
            "la caisse, les commandes et le suivi de l'officine."
        ),
        "quincaillerie": (
            "Pour une quincaillerie, Nyama suit le stock, les ruptures, les ventes "
            "en caisse et les commandes fournisseurs."
        ),
        "agence": (
            "Pour une agence de voyages, Nyama gère les offres, les réservations, "
            "les dossiers clients, les acomptes et les soldes."
        ),
        "boulangerie": (
            "Pour une boulangerie, Nyama adapte le catalogue et la caisse au métier. "
            "Aucun forfait n'était affiché sur la page métier : une démo ou un devis permet d'avancer."
        ),
        "optique": "Pour une optique, Nyama adapte le catalogue et la caisse au métier.",
        "librairie": (
            "Pour une librairie, Nyama adapte le catalogue et la caisse au métier. "
            "Aucun forfait n'était affiché sur la page métier : une démo ou un devis permet d'avancer."
        ),
        "fleuriste": "Pour un fleuriste, Nyama adapte le catalogue et la caisse au métier.",
        "cave": "Pour une cave à vins, Nyama adapte le catalogue et la caisse au métier.",
        "commerce": "Pour un commerce, Nyama adapte le catalogue, la caisse et le stock au métier.",
    },
    "en": {
        "restaurant": (
            "For a restaurant, Nyama covers reservations, the digital menu, "
            "orders, the floor plan and kitchen tracking."
        ),
        "pharmacie": (
            "For a pharmacy, Nyama helps manage the medicine catalog, "
            "the till, orders and day-to-day tracking."
        ),
        "quincaillerie": (
            "For a hardware store, Nyama tracks stock, shortages, till sales "
            "and supplier orders."
        ),
        "agence": (
            "For a travel agency, Nyama manages offers, bookings, "
            "customer files, deposits and balances."
        ),
        "boulangerie": (
            "For a bakery, Nyama adapts the catalog and till to the trade. "
            "No plan was displayed on the industry page: a demo or quote is the next step."
        ),
        "optique": "For an optical shop, Nyama adapts the catalog and till to the trade.",
        "librairie": (
            "For a bookshop, Nyama adapts the catalog and till to the trade. "
            "No plan was displayed on the industry page: a demo or quote is the next step."
        ),
        "fleuriste": "For a florist, Nyama adapts the catalog and till to the trade.",
        "cave": "For a wine cellar, Nyama adapts the catalog and till to the trade.",
        "commerce": "For a retail shop, Nyama adapts the catalog, till and stock to the trade.",
    },
}

MODULE_REPLIES = {
    "fr": {
        "notifications": [
            "Oui. Nyama envoie des notifications en temps réel.",
            "Elles concernent les commandes, le stock, les paiements, les réservations et les messages d'équipe.",
            "Des notifications WhatsApp servent aussi aux confirmations, au suivi et aux promotions.",
            "La plateforme notifie notamment les nouvelles commandes, les réservations et les interactions clients.",
        ],
        "catalog": [
            "Le catalogue Nyama regroupe les articles, plats, médicaments, pièces ou offres.",
            "Chaque élément peut avoir une catégorie, un prix et une disponibilité.",
            "Le menu digital affiche images, prix et disponibilité, et se modifie en temps réel.",
        ],
        "orders": [
            "La caisse Nyama gère les ventes et les commandes clients.",
            "Vous suivez les statuts et l'historique, en magasin comme à distance.",
            "La commande en ligne est suivie en temps réel.",
        ],
        "invoicing": [
            "Nyama produit les factures et les tickets de l'établissement.",
            "Les mentions légales sont adaptées à l'activité.",
        ],
        "suppliers": [
            "Nyama tient les fiches fournisseurs et les commandes d'achat.",
            "Vous enregistrez les réceptions et consultez l'historique des achats.",
        ],
        "accounting": [
            "La comptabilité Nyama s'appuie sur les ventes et les charges.",
            "Elle produit le journal, le grand livre et les états SYSCOHADA.",
        ],
        "team": [
            "Nyama gère les employés du point de vente.",
            "Les rôles prévus sont notamment caisse, gérant et stock.",
            "Les droits sont attribués selon la fonction.",
        ],
        "dashboards": [
            "Les tableaux de bord Nyama suivent les ventes, le stock, les clients et l'activité du jour.",
            "L'affichage se filtre selon le métier.",
        ],
        "chatbot": [
            "Nyama propose un chatbot WhatsApp et un chat pour informer les clients.",
            "Il sert aussi aux réservations et aux commandes.",
            "Le chatbot client est disponible 24h/24 et 7j/7. Il ne remplace pas les horaires du support humain.",
        ],
        "promotions": [
            "Nyama permet de créer des remises, des offres, des plats du jour et des campagnes.",
            "Ces promotions s'appliquent à tous les types de points de vente.",
        ],
        "loyalty": [
            "La fidélisation Nyama s'appuie sur les fiches clients.",
            "Vous consultez l'historique des visites ou des achats.",
            "Les offres et les points de fidélité dépendent du métier.",
        ],
        "stock": [
            "Nyama suit les niveaux de stock et les entrepôts.",
            "Vous avez des alertes de seuil, des inventaires et le réapprovisionnement.",
            "Les mouvements entre entrepôts sont aussi suivis.",
        ],
        "payment": [
            "Nyama encaisse en espèces, Mobile Money, carte et autres moyens configurables.",
            "Le paiement en ligne passe par des passerelles sécurisées, dont CamerPay.",
        ],
        "reservation": [
            "Le client réserve via le chatbot WhatsApp, qui le guide jusqu'à la confirmation.",
            "Pour un restaurant, cela couvre aussi le plan de salle et les confirmations automatiques.",
        ],
    },
    "en": {
        "notifications": [
            "Yes. Nyama sends notifications in real time.",
            "They cover orders, stock, payments, reservations and team messages.",
            "WhatsApp notifications are also used for confirmations, tracking and promotions.",
            "The platform also notifies new orders, reservations and customer interactions.",
        ],
        "catalog": [
            "The Nyama catalog holds items, dishes, medicines, parts or offers.",
            "Each item can have a category, a price and an availability.",
            "The digital menu shows images, prices and availability, and updates in real time.",
        ],
        "orders": [
            "The Nyama till handles sales and customer orders.",
            "You track statuses and history, in store and remotely.",
            "Online orders are tracked in real time.",
        ],
        "invoicing": [
            "Nyama produces the establishment invoices and receipts.",
            "Legal mentions are adapted to the business.",
        ],
        "suppliers": [
            "Nyama keeps supplier records and purchase orders.",
            "You record goods receipts and review purchase history.",
        ],
        "accounting": [
            "Nyama accounting uses sales and expenses.",
            "It produces the journal, general ledger and SYSCOHADA statements.",
        ],
        "team": [
            "Nyama manages the point-of-sale staff.",
            "Roles include cashier, manager and stock.",
            "Permissions are assigned by function.",
        ],
        "dashboards": [
            "Nyama dashboards track sales, stock, customers and daily activity.",
            "The view is filtered by industry.",
        ],
        "chatbot": [
            "Nyama provides a WhatsApp chatbot and chat to inform customers.",
            "It is also used for reservations and orders.",
            "The customer chatbot is available 24/7. It does not replace human support hours.",
        ],
        "promotions": [
            "Nyama lets you create discounts, offers, daily specials and campaigns.",
            "These promotions apply to every type of point of sale.",
        ],
        "loyalty": [
            "Nyama loyalty uses customer records.",
            "You can review visit or purchase history.",
            "Offers and loyalty points depend on the industry.",
        ],
        "stock": [
            "Nyama tracks stock levels and warehouses.",
            "You get threshold alerts, inventories and replenishment.",
            "Transfers between warehouses are also tracked.",
        ],
        "payment": [
            "Nyama accepts cash, Mobile Money, card and other configurable methods.",
            "Online payment goes through secure gateways, including CamerPay.",
        ],
        "reservation": [
            "The customer books through the WhatsApp chatbot, which guides them until confirmation.",
            "For a restaurant, this also covers the floor plan and automatic confirmations.",
        ],
    },
}

PRICING_BY_INDUSTRY = {
    "fr": {
        "restaurant": (
            "Pour un restaurant, les tarifs publiés sont : Starter 5 000 FCFA par mois, "
            "Pro 10 000, Entreprise 20 000 et Custom 10 000."
        ),
        "pharmacie": "Pour une pharmacie, le tarif Starter publié est de 10 000 FCFA par mois.",
        "quincaillerie": (
            "Pour une quincaillerie, les tarifs publiés sont : Starter 10 000 FCFA par mois "
            "et Pro 20 000 FCFA par mois."
        ),
        "agence": "Pour une agence, le tarif Starter publié est de 10 000 FCFA par mois, avec le chat client.",
    },
    "en": {
        "restaurant": (
            "For a restaurant, published prices are: Starter 5,000 FCFA per month, "
            "Pro 10,000, Entreprise 20,000 and Custom 10,000."
        ),
        "pharmacie": "For a pharmacy, the published Starter price is 10,000 FCFA per month.",
        "quincaillerie": (
            "For a hardware store, published prices are: Starter 10,000 FCFA per month "
            "and Pro 20,000 FCFA per month."
        ),
        "agence": "For an agency, the published Starter price is 10,000 FCFA per month, including customer chat.",
    },
}


def _lang(language: str) -> str:
    return "en" if language == "en" else "fr"


def _cta(language: str, has_account: str) -> Optional[str]:
    if has_account == "yes":
        return None
    if language == "en":
        return (
            "If you do not have an account yet, you can create one at "
            "https://nyama-app.com/register, or request a demo with no bank card: "
            "https://nyama-app.com/demos"
        )
    return (
        "Si vous n'avez pas encore de compte, vous pouvez le créer ici : "
        "https://nyama-app.com/register. Une démo sans carte bancaire est aussi possible : "
        "https://nyama-app.com/demos"
    )


def _ask_account(language: str) -> str:
    if language == "en":
        return "Do you already have a Nyama account, or are you discovering the platform?"
    return "Avez-vous déjà un compte Nyama, ou vous découvrez la plateforme ?"


def _ask_industry(language: str) -> str:
    if language == "en":
        return (
            "To tailor this to your business, what type of establishment do you run? "
            "Restaurant, pharmacy, hardware store, travel agency, or another activity?"
        )
    return (
        "Pour vous répondre plus précisément, quel type d'établissement gérez-vous ? "
        "Restaurant, pharmacie, quincaillerie, agence de voyages, ou une autre activité ?"
    )


def _hit_text(hits: List[Dict], *needles: str) -> str:
    for hit in hits:
        text = (hit.get("text") or "").strip()
        lowered = text.lower()
        if any(needle.lower() in lowered for needle in needles):
            return text
    return (hits[0].get("text") or "").strip() if hits else ""


def _clean_fact(text: str) -> str:
    cleaned = (text or "").strip()
    if " : " in cleaned[:40]:
        label, rest = cleaned.split(" : ", 1)
        if len(label.split()) <= 3 and "paiement" not in label.lower() and "tarif" not in label.lower():
            return rest[0].upper() + rest[1:] if rest else cleaned
    return cleaned


def _split_facts(text: str) -> List[str]:
    cleaned = _clean_fact(text)
    parts = []
    for sentence in cleaned.replace("? ", "?|").replace(". ", ".|").split("|"):
        piece = sentence.strip()
        if piece:
            parts.append(piece)
    return parts or ([cleaned] if cleaned else [])


def _follow_ups(
    language: str,
    profile: Dict[str, str],
    topic: Optional[str],
    ask_profile: bool,
) -> List[str]:
    messages: List[str] = []
    industry = profile.get("industry") or ""
    has_account = profile.get("has_account") or ""
    skip_cta = topic in {
        "contact",
        "newsletter",
        "account",
        "demo",
        "notifications",
        "catalog",
        "orders",
        "invoicing",
        "suppliers",
        "accounting",
        "team",
        "dashboards",
        "chatbot",
        "promotions",
        "loyalty",
        "stock",
        "payment",
        "reservation",
        "security",
    }

    if ask_profile and not industry and profile.get("asked_industry") != "yes":
        messages.append(_ask_industry(language))
        profile["awaiting"] = "industry"
        profile["asked_industry"] = "yes"
    elif ask_profile and not has_account and profile.get("asked_account") != "yes":
        messages.append(_ask_account(language))
        profile["awaiting"] = "account"
        profile["asked_account"] = "yes"

    if not skip_cta:
        cta = _cta(language, has_account)
        if cta:
            messages.append(cta)
    return messages


def rephrase_message(language: str) -> str:
    if language == "en":
        return "I did not understand that. Could you rephrase your question about Nyama?"
    return "Je n'ai pas compris. Pouvez-vous reformuler votre question sur Nyama ?"


def _pick_variant(options: List[str], seed: str) -> str:
    if not options:
        return ""
    index = sum(ord(char) for char in (seed or "")) % len(options)
    return options[index]


def insult_clarify_message(language: str, seed: str = "") -> str:
    if language == "en":
        options = [
            "I just want us to stay professional.",
            "I want us to be professional.",
            "I would like us to stay professional.",
        ]
    else:
        options = [
            "Je veux juste que nous restions professionnels.",
            "Je veux que nous soyons professionnels.",
            "J'aimerais que nous soyons professionnels.",
        ]
    return _pick_variant(options, seed)


def insult_ack_message(language: str, seed: str = "") -> str:
    if language == "en":
        options = [
            "Thank you. What would you like to know about Nyama?",
            "You're welcome. Do you have a question about the Nyama platform?",
            "It is a pleasure to assist you with the Nyama product.",
            "Thank you. We can continue.",
        ]
    else:
        options = [
            "Merci. Que voulez-vous connaître sur Nyama ?",
            "Je vous en prie. Avez-vous une question sur la plateforme Nyama ?",
            "Vous êtes spécial. C'est un plaisir de pouvoir vous assister sur le produit Nyama.",
            "Merci beaucoup. Nous pouvons continuer.",
        ]
    return _pick_variant(options, seed)


HOW_ARE_YOU_REPLIES = {
    "fr": [
        "Je vais très bien, merci ! Tant que vous êtes satisfait de mes services, je suis en pleine forme.",
        "Je vais bien, merci ! Et je reste en forme tant que vous êtes satisfait de mes services.",
        "Je vais très bien, merci de demander ! Mon secret pour rester en forme : vous voir satisfait de mes services.",
        "Je vais bien, merci. Tant que vous êtes content de mes services, tout va pour le mieux pour moi aussi.",
        "Ça va très bien, merci ! Et ça continue tant que vous êtes satisfait de mes services.",
        "Je vous remercie, je vais bien. Je reste en forme tant que vous êtes satisfait de mes services.",
        "Très bien, merci ! Tant que vous êtes satisfait, je le suis aussi.",
    ],
    "en": [
        "I am very well, thank you! As long as you are happy with my service, I am in great shape.",
        "I am well, thank you! I stay in good shape as long as you are happy with my service.",
        "I am very well, thank you for asking! My secret is seeing you happy with my service.",
        "I am well, thank you. As long as you are happy with my service, all is well for me too.",
        "I am doing very well, thank you! And it stays that way as long as you are happy with my service.",
        "Thank you, I am well. I stay in good shape as long as you are happy with my service.",
        "Very well, thank you! As long as you are happy, so am I.",
    ],
}


MISSING_PAYMENT_REPLIES = {
    "fr": [
        "Merci pour votre intérêt pour Nyama. Pour cette préoccupation, veuillez vous rapprocher de notre agence la plus proche ou contacter notre équipe. Ils apporteront une solution à votre requête.",
        "Merci de votre intérêt pour Nyama. Pour ce type de situation, je vous invite à vous rapprocher de notre agence la plus proche ou à contacter notre équipe : ils trouveront une solution adaptée à votre demande.",
        "Merci pour votre intérêt pour Nyama. Pour votre préoccupation, veuillez contacter notre équipe ou vous rendre dans notre agence la plus proche ; une solution vous sera proposée.",
        "Merci pour votre intérêt pour Nyama ! Pour votre situation, le mieux est de vous rapprocher de notre agence la plus proche ou de contacter notre équipe. Ils vous apporteront une solution adaptée.",
        "Nous vous remercions de l'intérêt porté à Nyama. Pour cette préoccupation, nous vous invitons à vous adresser à notre agence la plus proche ou à notre équipe, qui saura répondre à votre demande.",
    ],
    "en": [
        "Thank you for your interest in Nyama. For this concern, please contact the nearest agency or our team. They will provide a solution for your request.",
        "Thank you for your interest in Nyama. For this situation, please contact the nearest agency or our team: they will find a solution suited to your request.",
        "Thank you for your interest in Nyama. For your concern, please contact our team or visit the nearest agency; a solution will be offered.",
        "Thank you for your interest in Nyama! For your situation, the best step is to contact the nearest agency or our team. They will provide a suitable solution.",
        "We thank you for your interest in Nyama. For this concern, please contact the nearest agency or our team, who will be able to answer your request.",
    ],
}


ORANGE_ONLY_ABSENT_REPLIES = {
    "fr": [
        "Oui, vous pouvez payer via Mobile Money, par carte bancaire ou en espèces en vous rapprochant de votre agence la plus proche.",
        "Oui, vous avez plusieurs options : payer via Mobile Money, par carte bancaire, ou en espèces en vous rendant dans votre agence la plus proche.",
        "Oui. Vous avez la possibilité de payer via Mobile Money, par carte bancaire ou en espèces auprès de votre agence la plus proche.",
    ],
    "en": [
        "Yes, you can pay via Mobile Money, by bank card, or in cash by contacting your nearest agency.",
        "Yes, you have several options: pay via Mobile Money, by bank card, or in cash by going to your nearest agency.",
        "Yes. You can pay via Mobile Money, by bank card, or in cash at your nearest agency.",
    ],
}


def _wallet_label(orange: bool, momo: bool, prefer_mobile: bool) -> Optional[str]:
    if orange and momo:
        return "mobile"
    if orange and not momo:
        return "mobile" if prefer_mobile else "orange"
    if momo and not orange:
        return "mobile" if prefer_mobile else "momo"
    return None


def _remaining_payment_methods(case: Dict[str, List[str]]) -> List[str]:
    absent = set(case.get("absent") or [])
    present = set(case.get("present") or [])
    if "mobile" in absent:
        absent.update({"orange", "momo"})

    if present and not absent:
        orange = "orange" in present
        momo = "momo" in present
        mobile = "mobile" in present or (orange and momo)
        named: List[str] = []
        wallet = _wallet_label(orange or mobile, momo or mobile, prefer_mobile=mobile or (orange and momo))
        if wallet:
            named.append(wallet)
        if "card" in present:
            named.append("card")
        if "cash" in present:
            named.append("cash")
        return named

    orange_ok = "orange" not in absent
    momo_ok = "momo" not in absent
    remaining: List[str] = []
    # If only Orange Money is missing, the published alternative stays "Mobile Money".
    prefer_mobile = absent == {"orange"} or (orange_ok and momo_ok)
    wallet = _wallet_label(orange_ok, momo_ok, prefer_mobile=prefer_mobile or (orange_ok and momo_ok))
    if "orange" in absent and momo_ok:
        wallet = "mobile"
    if wallet:
        remaining.append(wallet)
    if "card" not in absent:
        remaining.append("card")
    if "cash" not in absent:
        remaining.append("cash")
    return remaining


def _payment_label(method: str, language: str) -> str:
    labels = {
        "fr": {
            "mobile": "Mobile Money",
            "orange": "Orange Money",
            "momo": "MOMO",
            "card": "carte bancaire",
            "cash": "espèces auprès de votre agence la plus proche",
        },
        "en": {
            "mobile": "Mobile Money",
            "orange": "Orange Money",
            "momo": "MOMO",
            "card": "bank card",
            "cash": "cash at your nearest agency",
        },
    }
    return labels[language][method]


def _join_payment_labels(methods: List[str], language: str) -> str:
    labels = [_payment_label(method, language) for method in methods]
    if not labels:
        return ""
    if len(labels) == 1:
        return labels[0]
    linker = " ou " if language == "fr" else " or "
    if len(labels) == 2:
        return linker.join(labels)
    comma = ", " if language == "fr" else ", "
    return comma.join(labels[:-1]) + linker + labels[-1]


def missing_payment_message(language: str, seed: str = "", case: Optional[Dict[str, List[str]]] = None) -> str:
    language = _lang(language)
    case = case or {"absent": ["orange", "momo", "card"], "present": []}
    absent = set(case.get("absent") or [])
    present = set(case.get("present") or [])
    digital_absent = {"orange", "momo", "card"} <= absent or (
        "mobile" in absent and "card" in absent
    )
    if digital_absent and "cash" not in present:
        return _pick_variant(MISSING_PAYMENT_REPLIES[language], seed)
    if absent == {"orange"} and not present:
        return _pick_variant(ORANGE_ONLY_ABSENT_REPLIES[language], seed)

    remaining = _remaining_payment_methods(case)
    if not remaining:
        return _pick_variant(MISSING_PAYMENT_REPLIES[language], seed)
    if remaining == ["cash"]:
        if language == "en":
            options = [
                "Yes, you can pay in cash by contacting your nearest agency.",
                "Yes. Cash payment is possible at your nearest agency.",
                "Yes, you can pay in cash at your nearest agency.",
            ]
        else:
            options = [
                "Oui, vous pouvez payer en espèces en vous rapprochant de votre agence la plus proche.",
                "Oui. Le paiement en espèces est possible auprès de votre agence la plus proche.",
                "Oui, vous pouvez régler en espèces auprès de votre agence la plus proche.",
            ]
        return _pick_variant(options, seed)
    joined = _join_payment_labels(remaining, language)
    if present and not absent:
        if language == "en":
            options = [
                f"Yes, you can pay with {joined}.",
                f"Yes. {joined[0].upper() + joined[1:]} can be used to pay for Nyama.",
                f"Yes, {joined} works for paying Nyama.",
            ]
        else:
            if remaining == ["cash"]:
                options = [
                    "Oui, vous pouvez payer en espèces en vous rapprochant de votre agence la plus proche.",
                    "Oui. Le paiement en espèces est possible auprès de votre agence la plus proche.",
                    "Oui, vous pouvez régler en espèces auprès de votre agence la plus proche.",
                ]
            else:
                options = [
                    f"Oui, vous pouvez payer via {joined}.",
                    f"Oui. Le paiement via {joined} est possible.",
                    f"Oui, vous pouvez utiliser {joined}.",
                ]
        return _pick_variant(options, seed)
    if language == "en":
        options = [
            f"Yes, you can pay with {joined}.",
            f"Yes, you have several options: {joined}.",
            f"Yes. You can use {joined}.",
        ]
    else:
        options = [
            f"Oui, vous pouvez payer via {joined}.",
            f"Oui, vous avez plusieurs options : {joined}.",
            f"Oui. Vous avez la possibilité de payer via {joined}.",
        ]
    return _pick_variant(options, seed)


def how_are_you_message(language: str, seed: str = "") -> str:
    language = _lang(language)
    return _pick_variant(HOW_ARE_YOU_REPLIES[language], seed)


def greet_messages(language: str, again: bool, profile: Dict[str, str]) -> List[str]:
    language = _lang(language)
    if again:
        messages = [
            "Je vous écoute. Que puis-je faire pour vous ?"
            if language == "fr"
            else "I am listening. How can I help you?"
        ]
    elif language == "en":
        messages = [
            "Hello, I am the Nyama assistant.",
            "I can help you see how Nyama can run your point of sale, from the till to stock and customer follow-up.",
        ]
    else:
        messages = [
            "Bonjour, je suis l'assistant Nyama.",
            "Je peux vous montrer comment Nyama peut gérer votre point de vente, de la caisse au stock et au suivi client.",
        ]
    if not profile.get("has_account") and profile.get("asked_account") != "yes":
        messages.append(_ask_account(language))
        profile["awaiting"] = "account"
        profile["asked_account"] = "yes"
    elif not profile.get("industry") and profile.get("asked_industry") != "yes":
        messages.append(_ask_industry(language))
        profile["awaiting"] = "industry"
        profile["asked_industry"] = "yes"
    return messages


def profile_reply(language: str, profile: Dict[str, str]) -> List[str]:
    language = _lang(language)
    messages: List[str] = []
    industry = profile.get("industry") or ""
    has_account = profile.get("has_account") or ""

    if industry:
        if language == "fr":
            messages.append(
                f"Merci. J'ai noté votre activité : {industry_label_safe(industry, language)}."
            )
        else:
            messages.append(
                f"Thank you. I have noted your activity: {industry_label_safe(industry, language)}."
            )
        pitch = INDUSTRY_PITCH[language].get(industry)
        if pitch:
            messages.append(pitch)
        if language == "fr":
            messages.append("Souhaitez-vous les services, les tarifs, ou la création de compte pour cette activité ?")
        else:
            messages.append("Would you like the services, the prices, or how to create an account for this activity?")
    else:
        if has_account == "yes" and language == "fr":
            messages.append("Parfait. Je peux vous aider sur l'utilisation de Nyama, le compte ou le support.")
        elif has_account == "yes":
            messages.append("Perfect. I can help with using Nyama, your account or support.")
        elif has_account == "no" and language == "fr":
            messages.append("Très bien. Nyama est fait pour centraliser la gestion d'un point de vente, sans multiplier les outils.")
        elif has_account == "no":
            messages.append("Very well. Nyama is built to centralize point-of-sale management in one place.")
        messages.append(_ask_industry(language))
        profile["awaiting"] = "industry"
        profile["asked_industry"] = "yes"

    cta = _cta(language, has_account)
    if cta:
        messages.append(cta)
    return messages


def social_message(key: str, language: str, profile: Dict[str, str]) -> List[str]:
    language = _lang(language)
    texts = {
        "goodbye_first": {
            "fr": "Au revoir. Quand vous voudrez avancer, le compte se crée sur https://nyama-app.com/register.",
            "en": "Goodbye. Whenever you are ready, you can create an account at https://nyama-app.com/register.",
        },
        "goodbye_again": {
            "fr": "À bientôt. Je reste disponible si vous revenez avec une question.",
            "en": "See you soon. I am here if you come back with a question.",
        },
        "thanks_first": {
            "fr": "Avec plaisir. Dites-moi si vous voulez voir les services, les tarifs ou la création de compte.",
            "en": "Happy to help. Tell me if you want to see the services, the prices or how to create an account.",
        },
        "thanks_again": {
            "fr": "Je vous en prie.",
            "en": "You're welcome.",
        },
        "identity": {
            "fr": "Je suis Adrielle, votre assistante. Je m'appuie sur la documentation produit pour vous répondre clairement, en français ou en anglais.",
            "en": "I am the Nyama assistant. I answer from the product documentation, clearly, in French or English.",
        },
        "contact": {
            "fr": "Vous pouvez joindre le support à support@nyama-app.com ou sur WhatsApp au +237 698 987 577.",
            "en": "You can reach support at support@nyama-app.com or on WhatsApp at +237 698 987 577.",
        },
        "contact_hours": {
            "fr": "Le support humain est disponible du lundi au vendredi de 8h00 à 18h00, et le samedi de 9h00 à 13h00. Le dimanche, il est fermé.",
            "en": "Human support is available Monday to Friday from 8:00 to 18:00, and Saturday from 9:00 to 13:00. It is closed on Sunday.",
        },
        "out_of_scope": {
            "fr": "Je suis là pour les questions sur Nyama : services, métiers, tarifs, compte ou support.",
            "en": "I am here for questions about Nyama: services, industries, pricing, account or support.",
        },
    }
    first = texts.get(key, {}).get(language) or texts.get(key, {}).get("fr") or ""
    messages = [first] if first else []
    if key == "contact":
        messages.append(texts["contact_hours"][language])
        messages.append(
            "La page contact est https://nyama-app.com/contact."
            if language == "fr"
            else "The contact page is https://nyama-app.com/contact."
        )
    if key == "out_of_scope":
        messages.append(
            "Que souhaitez-vous savoir sur la gestion de votre point de vente ?"
            if language == "fr"
            else "What would you like to know about managing your point of sale?"
        )
        cta = _cta(language, profile.get("has_account") or "")
        if cta:
            messages.append(cta)
    if key == "goodbye_first" and profile.get("has_account") == "yes":
        messages = [
            "Au revoir. Pour le support, écrivez à support@nyama-app.com."
            if language == "fr"
            else "Goodbye. For support, write to support@nyama-app.com."
        ]
    return messages


def compose_reply(
    question: str,
    hits: List[Dict],
    language: str,
    profile: Dict[str, str],
    already_answered: bool = False,
) -> List[str]:
    language = _lang(language)
    topic = hits[0].get("topic") if hits else None
    industry = profile.get("industry") or ""
    messages: List[str] = []

    if already_answered:
        messages.append(
            "Je vous ai déjà répondu sur ce point. Voici l'essentiel :"
            if language == "fr"
            else "I already answered that. Here is the key point:"
        )

    if not hits:
        messages.append(fallback_text(language))
        messages.extend(_follow_ups(language, profile, topic, ask_profile=False))
        return [item for item in messages if item]

    if topic == "services":
        if language == "fr":
            messages.append(
                "Nyama propose les services nécessaires pour gérer un point de vente au quotidien."
            )
            messages.append(
                "Vous y trouvez le catalogue, la caisse et les commandes, la facturation, les paiements, le stock, les fournisseurs, l'équipe et les tableaux de bord."
            )
            messages.append(
                "S'y ajoutent les conversations clients, les notifications, les promotions, la fidélisation et les réservations WhatsApp."
            )
        else:
            messages.append(
                "Nyama provides the services needed to run a point of sale day to day."
            )
            messages.append(
                "You get the catalog, till and orders, invoicing, payments, stock, suppliers, team and dashboards."
            )
            messages.append(
                "It also includes customer conversations, notifications, promotions, loyalty and WhatsApp reservations."
            )
    elif topic == "overview":
        definition = _hit_text(
            hits, "plateforme web", "point-of-sale management platform"
        )
        operations = _hit_text(hits, "centralise les opérations", "centralizes operations")
        messages.append(definition)
        if operations and operations != definition:
            messages.append(operations)
        if language == "fr":
            messages.append(
                "L'idée est de centraliser la gestion du point de vente dans une seule interface web."
            )
        else:
            messages.append(
                "The goal is to centralize point-of-sale management in one web interface."
            )
    elif topic == "pricing":
        priced = PRICING_BY_INDUSTRY[language].get(industry)
        if priced:
            messages.append(priced)
            messages.append(
                "Le détail à jour est sur https://nyama-app.com/pricing. Un engagement de 12 mois ou plus donne 20 % de remise."
                if language == "fr"
                else "The current list is on https://nyama-app.com/pricing. A 12-month commitment or longer gets 20% off."
            )
        else:
            if language == "fr":
                messages.append(
                    "Les tarifs sont mensuels, en FCFA, et dépendent du métier. "
                    "Un restaurant commence à 5 000 FCFA par mois ; quincaillerie, agence et pharmacie commencent à 10 000 FCFA par mois."
                )
            else:
                messages.append(
                    "Prices are monthly, in FCFA, and depend on the industry. "
                    "A restaurant starts at 5,000 FCFA per month; hardware store, agency and pharmacy start at 10,000 FCFA per month."
                )
            messages.append(
                "Le détail à jour est sur https://nyama-app.com/pricing."
                if language == "fr"
                else "The current list is on https://nyama-app.com/pricing."
            )
    elif topic == "industry" or (
        industry and topic in {None, "overview", "services"}
    ):
        pitch = INDUSTRY_PITCH[language].get(industry)
        if pitch:
            messages.append(pitch)
        else:
            messages.append(_clean_fact(hits[0].get("text") or ""))
    elif topic == "demo":
        if language == "fr":
            messages.append("Oui. Vous pouvez demander une démo Nyama avant de souscrire.")
            messages.append("La demande se fait en 3 étapes, sans carte bancaire.")
            messages.append(
                "Nyama vous recontacte sous 48 heures et envoie les accès par e-mail."
            )
            messages.append(
                "La démo guidée présente notamment la caisse, le stock, les réservations et l'équipe."
            )
            messages.append("Vous pouvez faire la demande ici : https://nyama-app.com/demos")
        else:
            messages.append("Yes. You can request a Nyama demo before subscribing.")
            messages.append("The request takes 3 steps, with no bank card.")
            messages.append(
                "Nyama gets back to you within 48 hours and sends access by email."
            )
            messages.append(
                "The guided demo covers till, stock, reservations and team."
            )
            messages.append("You can send the request here: https://nyama-app.com/demos")
    elif topic in {
        "notifications",
        "catalog",
        "orders",
        "invoicing",
        "suppliers",
        "accounting",
        "team",
        "dashboards",
        "chatbot",
        "promotions",
        "loyalty",
    }:
        messages.extend(MODULE_REPLIES[language][topic])
    elif topic == "account":
        if language == "fr":
            messages.append(
                "Pour créer un compte, ouvrez https://nyama-app.com/register."
            )
            messages.append(
                "L'inscription se fait en 4 étapes : compte propriétaire, point de vente, forfait, puis paiement."
            )
            messages.append(
                "Vous pouvez aussi demander une démo avant de souscrire : https://nyama-app.com/demos"
            )
        else:
            messages.append("To create an account, open https://nyama-app.com/register.")
            messages.append(
                "Sign-up has 4 steps: owner account, point of sale, plan, then payment."
            )
            messages.append(
                "You can also request a demo before subscribing: https://nyama-app.com/demos"
            )
    else:
        lead = {
            "fr": {
                "payment": "Pour les paiements, voici ce que Nyama prévoit.",
                "stock": "Pour le stock, voici ce que Nyama permet de suivre.",
                "reservation": "Pour les réservations, voici le parcours prévu.",
                "security": "Sur la sécurité, la documentation Nyama indique ceci.",
                "contact": "Voici comment joindre Nyama.",
            },
            "en": {
                "payment": "For payments, here is what Nyama provides.",
                "stock": "For stock, here is what Nyama lets you track.",
                "reservation": "For reservations, here is the expected flow.",
                "security": "On security, the Nyama documentation says this.",
                "contact": "Here is how to reach Nyama.",
            },
        }
        intro = lead[language].get(topic or "")
        if intro:
            messages.append(intro)
        messages.extend(_split_facts(hits[0].get("text") or ""))
        if (
            len(hits) > 1
            and hits[1].get("source") == hits[0].get("source")
            and topic not in {"account"}
        ):
            messages.extend(_split_facts(hits[1].get("text") or ""))

    if industry and topic in {"services", "overview"}:
        pitch = INDUSTRY_PITCH[language].get(industry)
        if pitch and pitch not in messages:
            messages.append(pitch)

    ask_profile = topic in {"services", "overview", "pricing", "industry"}
    messages.extend(
        _follow_ups(
            language,
            profile,
            topic,
            ask_profile=ask_profile and not already_answered,
        )
    )
    # Deduplicate while keeping order.
    unique: List[str] = []
    for item in messages:
        text = (item or "").strip()
        if text and text not in unique:
            unique.append(text)
    return unique


def industry_retrieval_hint(industry: str) -> str:
    # Only the industry name: a longer hint could change topic detection.
    return industry or ""
