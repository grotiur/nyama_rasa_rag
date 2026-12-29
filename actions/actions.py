import hashlib
import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet

from .dialogue import (
    compose_reply,
    greet_messages,
    how_are_you_message,
    missing_payment_message,
    industry_retrieval_hint,
    insult_ack_message,
    insult_clarify_message,
    profile_reply,
    rephrase_message,
    social_message,
)
from .profile import empty_profile, is_profile_answer, update_profile
from .rag.generate import fallback_text, llm_messages
from .rag.language import detect_language, normalize_lang
from .rag.slang import normalize_user_text
from .rag.query import (
    PRODUCT_HINT,
    blocked_reason,
    is_how_are_you,
    is_insult_acknowledgement,
    is_insult_clarification,
    is_nonsense,
    is_pure_social,
    is_short_social,
    looks_like_product_question,
    payment_case,
)
from .rag.retrieve import retrieve

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def _raw_message(tracker: Tracker) -> str:
    return (tracker.latest_message or {}).get("text") or ""


def _message_text(tracker: Tracker) -> str:
    raw = _raw_message(tracker)
    return normalize_user_text(raw) or raw


def _intent_confidence(tracker: Tracker) -> float:
    intent = (tracker.latest_message or {}).get("intent") or {}
    try:
        return float(intent.get("confidence") or 0.0)
    except (TypeError, ValueError):
        return 0.0


def resolve_language(tracker: Tracker) -> str:
    previous_raw = tracker.get_slot("user_language")
    previous = normalize_lang(previous_raw, fallback="fr")
    text = _message_text(tracker)
    if previous_raw and is_short_social(_raw_message(tracker)):
        return previous
    return detect_language(text, fallback=previous)


def _user_events(tracker: Tracker):
    return [event for event in tracker.events if event.get("event") == "user"]


def _is_first_user_turn(tracker: Tracker) -> bool:
    return len(_user_events(tracker)) <= 1


def _count_intent(tracker: Tracker, name: str) -> int:
    total = 0
    for event in _user_events(tracker):
        parse = event.get("parse_data") or {}
        intent = (parse.get("intent") or {}).get("name")
        if intent == name:
            total += 1
    return total


def _answer_key(question: str) -> str:
    normalized = " ".join((question or "").lower().split())
    return hashlib.md5(normalized.encode("utf-8")).hexdigest()


def _should_use_rag(tracker: Tracker, social_intent: str) -> bool:
    text = _message_text(tracker)
    if looks_like_product_question(text):
        return True
    if is_pure_social(text, social_intent):
        return False
    if _intent_confidence(tracker) < 0.72 and len(text.split()) >= 4:
        return True
    return False


def _profile_from_tracker(tracker: Tracker) -> Dict[str, str]:
    profile = empty_profile()
    profile["industry"] = tracker.get_slot("user_industry") or ""
    profile["has_account"] = tracker.get_slot("has_account") or ""
    profile["awaiting"] = tracker.get_slot("awaiting_profile") or ""
    profile["asked_industry"] = "yes" if tracker.get_slot("asked_industry") else ""
    profile["asked_account"] = "yes" if tracker.get_slot("asked_account") else ""
    return profile


def _profile_slots(profile: Dict[str, str], language: str) -> List[SlotSet]:
    return [
        SlotSet("user_language", language),
        SlotSet("user_industry", profile.get("industry") or ""),
        SlotSet("has_account", profile.get("has_account") or ""),
        SlotSet("awaiting_profile", profile.get("awaiting") or ""),
        SlotSet("asked_industry", profile.get("asked_industry") == "yes"),
        SlotSet("asked_account", profile.get("asked_account") == "yes"),
    ]


def _utter(dispatcher: CollectingDispatcher, messages: List[str]) -> None:
    for text in messages:
        cleaned = (text or "").strip()
        if cleaned:
            dispatcher.utter_message(text=cleaned)


def _handle_profile_turn(
    dispatcher: CollectingDispatcher, tracker: Tracker, language: str
) -> List[SlotSet]:
    profile = update_profile(_message_text(tracker), _profile_from_tracker(tracker))
    messages = profile_reply(language, profile)
    _utter(dispatcher, messages)
    return _profile_slots(profile, language) + [
        SlotSet("last_social_intent", ""),
        SlotSet("last_user_question", _message_text(tracker)),
    ]


def _rag_events(dispatcher: CollectingDispatcher, tracker: Tracker):
    question = _message_text(tracker)
    language = resolve_language(tracker)
    profile = update_profile(question, _profile_from_tracker(tracker))
    last_question = tracker.get_slot("last_user_question") or ""
    top_k = int(os.getenv("RAG_TOP_K", "3"))
    min_score = float(os.getenv("RAG_MIN_SCORE", "0.34"))
    hint = industry_retrieval_hint(profile.get("industry") or "")
    hits = retrieve(
        question,
        top_k=top_k,
        min_score=min_score,
        language=language,
        last_question=last_question,
        profile_hint=hint or None,
    )
    key = _answer_key(question)
    already = bool(tracker.get_slot("last_answer_key") == key and hits)
    history = f"Q: {last_question}" if last_question else ""
    messages = llm_messages(
        question,
        hits,
        language,
        history=history,
        already_answered=already,
        profile=profile,
    )
    if not messages:
        messages = [fallback_text(language)]
    _utter(dispatcher, messages)
    return _profile_slots(profile, language) + [
        SlotSet("rag_sources", [h.get("source") for h in hits]),
        SlotSet("last_user_question", question),
        SlotSet("last_answer_key", key if hits else tracker.get_slot("last_answer_key")),
        SlotSet("last_social_intent", ""),
    ]


def _user_texts(tracker: Tracker) -> List[str]:
    texts = []
    for event in tracker.events:
        if event.get("event") == "user":
            texts.append(event.get("text") or "")
    return texts


def _guard_nonsense(dispatcher: CollectingDispatcher, tracker: Tracker, language: str):
    raw = _raw_message(tracker)
    text = _message_text(tracker)
    profile = _profile_from_tracker(tracker)
    reason = blocked_reason(raw) or blocked_reason(text)
    if reason == "child_sex":
        illegal = (
            "This is illegal."
            if language == "en"
            else "C'est illégal."
        )
        dispatcher.utter_message(text=illegal)
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "blocked"),
        ]
    if reason == "insult":
        polite = (
            "Please stay polite."
            if language == "en"
            else "Restez poli s'il vous plaît."
        )
        dispatcher.utter_message(text=polite)
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "insult"),
        ]
    if reason == "blocked":
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "blocked"),
        ]
    previous_social = tracker.get_slot("last_social_intent") or ""
    if previous_social in {"insult", "insult_clarify"}:
        if is_insult_clarification(text):
            dispatcher.utter_message(text=insult_clarify_message(language, text))
            return _profile_slots(profile, language) + [
                SlotSet("last_social_intent", "insult_clarify"),
            ]
        if is_insult_acknowledgement(text):
            dispatcher.utter_message(text=insult_ack_message(language, text))
            return _profile_slots(profile, language) + [
                SlotSet("last_social_intent", "insult_repaired"),
            ]
    if is_profile_answer(text, profile.get("awaiting") or ""):
        return None
    if not is_nonsense(text):
        return None
    previous = _user_texts(tracker)[:-1]
    if previous and is_nonsense(previous[-1]):
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "nonsense"),
        ]
    dispatcher.utter_message(text=rephrase_message(language))
    return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "nonsense"),
    ]


def _pure_social_kind(text: str) -> str:
    if is_pure_social(text, "greet"):
        return "greet"
    if is_pure_social(text, "goodbye"):
        return "goodbye"
    if is_pure_social(text, "thanks"):
        return "thanks"
    return ""


def _maybe_pure_social(dispatcher: CollectingDispatcher, tracker: Tracker, language: str):
    text = _message_text(tracker)
    raw = _raw_message(tracker)
    if is_how_are_you(raw) or is_how_are_you(text):
        profile = update_profile(text, _profile_from_tracker(tracker))
        dispatcher.utter_message(text=how_are_you_message(language, raw or text))
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "how_are_you"),
        ]
    situation = payment_case(raw)
    if situation is not None:
        profile = update_profile(text, _profile_from_tracker(tracker))
        dispatcher.utter_message(
            text=missing_payment_message(language, raw or text, situation)
        )
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "missing_payment"),
        ]
    kind = _pure_social_kind(text)
    if not kind:
        return None
    profile = update_profile(text, _profile_from_tracker(tracker))
    if kind == "greet":
        already = bool(tracker.get_slot("greeted")) and not _is_first_user_turn(tracker)
        _utter(dispatcher, greet_messages(language, already, profile))
        return _profile_slots(profile, language) + [
            SlotSet("greeted", True),
            SlotSet("said_goodbye", False),
            SlotSet("last_social_intent", "greet"),
        ]
    if kind == "goodbye":
        already = bool(tracker.get_slot("said_goodbye")) or _count_intent(tracker, "goodbye") > 1
        key = "goodbye_again" if already else "goodbye_first"
        _utter(dispatcher, social_message(key, language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("said_goodbye", True),
            SlotSet("last_social_intent", "goodbye"),
        ]
    already = tracker.get_slot("last_social_intent") == "thanks"
    key = "thanks_again" if already else "thanks_first"
    _utter(dispatcher, social_message(key, language, profile))
    return _profile_slots(profile, language) + [
        SlotSet("last_social_intent", "thanks"),
    ]


def _maybe_profile_or_rag(dispatcher, tracker, language, social_intent=None):
    text = _message_text(tracker)
    profile = _profile_from_tracker(tracker)
    if is_profile_answer(text, profile.get("awaiting") or ""):
        return _handle_profile_turn(dispatcher, tracker, language)
    if social_intent and _should_use_rag(tracker, social_intent):
        return _rag_events(dispatcher, tracker)
    return None


class ActionRagAnswer(Action):
    def name(self) -> str:
        return "action_rag_answer"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language)
        if handled is not None:
            return handled
        return _rag_events(dispatcher, tracker)


class ActionGreet(Action):
    def name(self) -> str:
        return "action_greet"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language, "greet")
        if handled is not None:
            return handled
        profile = update_profile(_message_text(tracker), _profile_from_tracker(tracker))
        already = bool(tracker.get_slot("greeted")) and not _is_first_user_turn(tracker)
        _utter(dispatcher, greet_messages(language, already, profile))
        return _profile_slots(profile, language) + [
            SlotSet("greeted", True),
            SlotSet("said_goodbye", False),
            SlotSet("last_social_intent", "greet"),
        ]


class ActionGoodbye(Action):
    def name(self) -> str:
        return "action_goodbye"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language, "goodbye")
        if handled is not None:
            return handled
        profile = _profile_from_tracker(tracker)
        already = bool(tracker.get_slot("said_goodbye")) or _count_intent(tracker, "goodbye") > 1
        key = "goodbye_again" if already else "goodbye_first"
        _utter(dispatcher, social_message(key, language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("said_goodbye", True),
            SlotSet("last_social_intent", "goodbye"),
        ]


class ActionThanks(Action):
    def name(self) -> str:
        return "action_thanks"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language, "thanks")
        if handled is not None:
            return handled
        profile = _profile_from_tracker(tracker)
        already = tracker.get_slot("last_social_intent") == "thanks"
        key = "thanks_again" if already else "thanks_first"
        _utter(dispatcher, social_message(key, language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "thanks"),
        ]


class ActionIdentity(Action):
    def name(self) -> str:
        return "action_identity"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        profile = _profile_from_tracker(tracker)
        _utter(dispatcher, social_message("identity", language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "bot_challenge"),
        ]


class ActionContact(Action):
    def name(self) -> str:
        return "action_contact"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language)
        if handled is not None:
            return handled
        if looks_like_product_question(_message_text(tracker)) and not is_pure_social(
            _message_text(tracker), "contact_support"
        ):
            text = _message_text(tracker).lower()
            contact_words = (
                "contact",
                "support",
                "téléphone",
                "telephone",
                "whatsapp",
                "email",
                "adresse",
                "phone",
                "humain",
                "human",
                "joindre",
                "situés",
                "situes",
                "located",
            )
            if not any(word in text for word in contact_words):
                return _rag_events(dispatcher, tracker)
        profile = _profile_from_tracker(tracker)
        _utter(dispatcher, social_message("contact", language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "contact_support"),
        ]


class ActionOutOfScope(Action):
    def name(self) -> str:
        return "action_out_of_scope"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        language = resolve_language(tracker)
        blocked = _guard_nonsense(dispatcher, tracker, language)
        if blocked is not None:
            return blocked
        social = _maybe_pure_social(dispatcher, tracker, language)
        if social is not None:
            return social
        handled = _maybe_profile_or_rag(dispatcher, tracker, language)
        if handled is not None:
            return handled
        if PRODUCT_HINT.search(_message_text(tracker)):
            return _rag_events(dispatcher, tracker)
        profile = _profile_from_tracker(tracker)
        _utter(dispatcher, social_message("out_of_scope", language, profile))
        return _profile_slots(profile, language) + [
            SlotSet("last_social_intent", "out_of_scope"),
        ]
