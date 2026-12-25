"""Évalue le classifieur NLU sur des phrases hors données d'entraînement."""
import asyncio
from pathlib import Path

from rasa.core.agent import Agent

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("bonjour", "greet"),
    ("hello", "greet"),
    ("au revoir", "goodbye"),
    ("merci beaucoup", "thanks"),
    ("tu es un bot ?", "bot_challenge"),
    ("comment contacter le support", "contact_support"),
    ("c'est quoi Nyama ?", "ask_nyama"),
    ("quels sont les tarifs ?", "ask_nyama"),
    ("Nyama marche pour une pharmacie ?", "ask_nyama"),
    ("how much does it cost?", "ask_nyama"),
    ("bonjour, quels sont les modules ?", "ask_nyama"),
    ("quel temps fait-il ?", "out_of_scope"),
    ("what is the weather today", "out_of_scope"),
]


async def main() -> None:
    models = sorted((ROOT / "models").glob("*.tar.gz"), key=lambda p: p.stat().st_mtime)
    agent = Agent.load(str(models[-1]))
    ok = 0
    for text, expected in CASES:
        parsed = await agent.parse_message(text)
        intent = parsed.get("intent", {}).get("name")
        confidence = parsed.get("intent", {}).get("confidence", 0)
        mark = "OK" if intent == expected else "KO"
        if intent == expected:
            ok += 1
        print(f"{mark} {intent:16} {confidence:.2f}  attendu={expected:16}  | {text}")
    print(f"\n{ok}/{len(CASES)} corrects")


if __name__ == "__main__":
    asyncio.run(main())
