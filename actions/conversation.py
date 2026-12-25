from typing import Dict

TEXTS: Dict[str, Dict[str, str]] = {
    "greet_first": {
        "fr": (
            "Bonjour, je suis l'assistant Nyama. Posez-moi une question sur la "
            "plateforme, les métiers, les modules ou le support."
        ),
        "en": (
            "Hello, I am the Nyama assistant. Ask me about the platform, "
            "industries, modules or support."
        ),
    },
    "greet_again": {
        "fr": "Je vous écoute. Quelle est votre question sur Nyama ?",
        "en": "I am listening. What would you like to know about Nyama?",
    },
    "goodbye_first": {
        "fr": "Au revoir. Pour toute suite, écrivez à support@nyama-app.com.",
        "en": "Goodbye. For anything else, write to support@nyama-app.com.",
    },
    "goodbye_again": {
        "fr": "À bientôt. Je reste disponible si vous revenez avec une question.",
        "en": "See you soon. I am here if you come back with a question.",
    },
    "thanks_first": {
        "fr": "Avec plaisir. Dites-moi si vous avez une autre question sur Nyama.",
        "en": "Happy to help. Ask me anything else about Nyama.",
    },
    "thanks_again": {
        "fr": "Je vous en prie.",
        "en": "You're welcome.",
    },
    "identity": {
        "fr": "Je suis l'assistant virtuel Nyama. Je m'appuie sur la documentation produit pour répondre.",
        "en": "I am the Nyama virtual assistant. I answer from the product documentation.",
    },
    "contact": {
        "fr": "Support Nyama : support@nyama-app.com · WhatsApp +237 698 987 577 · https://nyama-app.com/contact",
        "en": "Nyama support: support@nyama-app.com · WhatsApp +237 698 987 577 · https://nyama-app.com/contact",
    },
    "out_of_scope": {
        "fr": (
            "Je peux uniquement répondre aux questions sur Nyama : métiers, modules, "
            "compte, tarifs ou support. Que voulez-vous savoir ?"
        ),
        "en": (
            "I can only answer questions about Nyama: industries, modules, "
            "account, pricing or support. What would you like to know?"
        ),
    },
}


def say(key: str, language: str) -> str:
    pack = TEXTS.get(key, {})
    return pack.get(language) or pack.get("fr") or ""
