"""Contrôle rapide de la recherche RAG sur quelques questions types."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from actions.rag.retrieve import retrieve  # noqa: E402

CASES = [
    ("qu'est-ce que Nyama", "fr", "présentation", "plateforme web"),
    ("quels sont les tarifs", "fr", "abonnement", "FCFA"),
    ("les tarification pour les restaurants", "fr", "tarifs restaurant", "Starter Restaurant"),
    ("prix pour un restaurant", "fr", "prix restaurant", "Starter Restaurant"),
    ("Comment créer un compte ?", "fr", "compte", "créer un compte"),
    ("créer un compte restaurant", "fr", "compte restaurant", "créer un compte"),
    ("comment payer avec Mobile Money", "fr", "paiement", "Mobile Money"),
    ("est-ce que ça marche pour une pharmacie", "fr", "métier", "Pharmacie"),
    ("comment contacter le support", "fr", "contact", "support@"),
    ("la plateforme est-elle sécurisée", "fr", "sécurité", "sécurisé"),
    ("what is Nyama", "en", "presentation", "point-of-sale"),
    ("c'est quoi Nyama", "fr", "presentation fr", "plateforme web"),
    ("je veux en savoir plus à propos de nyama", "fr", "overview fr", "plateforme web"),
    ("peux-tu m'en dire plus sur Nyama?", "fr", "overview dire plus", "plateforme web"),
    ("i want to know about nyama", "en", "overview en", "point-of-sale management platform"),
    ("en savoir plus sur les tarifs", "fr", "overview ne vole pas tarifs", "FCFA"),
    ("tell me about creating an account", "en", "overview ne vole pas compte", "account"),
    ("i want to know about the prices", "en", "overview ne vole pas prix", "FCFA"),
    ("quels sont vos services ?", "fr", "services fr", "Les services Nyama"),
    ("what services do you offer?", "en", "services en", "Nyama services"),
    ("quelles sont vos fonctionnalités ?", "fr", "fonctionnalites", "Les services Nyama"),
    ("quels modules proposez-vous ?", "fr", "modules", "Les services Nyama couvrent"),
    ("Je veux une démo", "fr", "demo fr", "3 étapes"),
    ("I want a demo", "en", "demo en", "3 steps"),
    ("comment demander une démo", "fr", "demo demande", "3 étapes"),
    (
        "can you tell me more about the notifications service ?",
        "en",
        "notifications en",
        "Notifications:",
    ),
    (
        "peux-tu m'en dire plus sur le service notifications ?",
        "fr",
        "notifications fr",
        "Notifications :",
    ),
    ("tell me more about the catalog service", "en", "catalog en", "Catalog:"),
    ("parle-moi du service de fidélisation", "fr", "loyalty fr", "Fidélisation"),
    ("comment réserver via WhatsApp", "fr", "reservation", "réserv"),
    ("what are the prices", "en", "pricing", "FCFA"),
    ("pricing for restaurants", "en", "pricing restaurant", "Starter Restaurant"),
    ("how to create an account", "en", "account", "create an account"),
    ("does it work for a restaurant", "en", "industry", "Restaurant:"),
    ("et les tarifs", "fr", "suivi tarifs", "FCFA"),
    ("cb les tarif resto", "fr", "argot tarifs resto", "Starter Restaurant"),
    ("le prix c'est how", "fr", "argot prix", "FCFA"),
    ("je go créer un compte", "fr", "argot compte", "créer un compte"),
    ("y a moyen de payer avec momo", "fr", "argot momo", "Mobile Money"),
    ("vs faites quoi", "fr", "argot services", "Les services Nyama"),
    ("nyama c koi", "fr", "argot overview", "plateforme web"),
    ("i wan demo", "fr", "camfranglais demo", "3 étapes"),
    ("ça marche pour mon resto", "fr", "argot resto", "Restaurant"),
    ("j'ai une quincaille", "fr", "argot quincaille", "uincailler"),
]


def main() -> None:
    last = "Nyama fonctionne pour un restaurant ?"
    ok = 0
    for question, language, label, expected in CASES:
        previous = last if question.startswith("et ") else None
        hits = retrieve(
            question, top_k=3, min_score=0.34, language=language, last_question=previous
        )
        top = hits[0]["text"] if hits else ""
        matched = expected.lower() in top.lower()
        ok += int(matched)
        mark = "OK" if matched else "KO"
        print(f"\n[{mark}] [{label}] {question}")
        if not hits:
            print("  (aucun passage)")
            continue
        for hit in hits:
            snippet = hit["text"].replace("\n", " ")[:110]
            print(f"  {hit['score']:.3f} | {hit['source']} | {hit['title']} | {snippet}")
        last = question
    print(f"\n{ok}/{len(CASES)} passages attendus en tête")


if __name__ == "__main__":
    main()
