import os
from pathlib import Path

from dotenv import load_dotenv
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet

from .rag.generate import fallback_text, llm_answer
from .rag.language import detect_language, normalize_lang
from .rag.retrieve import retrieve

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _message_text(tracker: Tracker) -> str:
    return (tracker.latest_message or {}).get("text") or ""


def resolve_language(tracker: Tracker) -> str:
    previous = normalize_lang(tracker.get_slot("user_language"), fallback="fr")
    return detect_language(_message_text(tracker), fallback=previous)


class ActionSetLanguage(Action):
    def name(self) -> str:
        return "action_set_language"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        return [SlotSet("user_language", resolve_language(tracker))]


class ActionRagAnswer(Action):
    def name(self) -> str:
        return "action_rag_answer"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        question = _message_text(tracker)
        language = resolve_language(tracker)
        top_k = int(os.getenv("RAG_TOP_K", "4"))
        min_score = float(os.getenv("RAG_MIN_SCORE", "0.28"))
        hits = retrieve(question, top_k=top_k, min_score=min_score, language=language)
        answer = llm_answer(question, hits, language) if hits else fallback_text(language)
        dispatcher.utter_message(text=answer)
        return [
            SlotSet("user_language", language),
            SlotSet("rag_sources", [h.get("source") for h in hits]),
        ]
