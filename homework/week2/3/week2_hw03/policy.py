"""The policy answer component behind one call, for the Week 1 assistant. Provided: do not edit.

    answer_policy_question(message, intake, as_of, client) -> PolicyAnswer

The Week 1 assistant turns a message into an intake record (intent, booking_id, room_id, topic,
missing_fields). For a policy question (intent "booking_policy" or "room_rules") it passes the original
message and that record here. This function scopes the question (the booking's room first, then the
record's room, else the whole campus), retrieves, packs, calls the model once through `client` with your
answer step and returns only verified text. `client` is any LangChain chat model: a ReplayChatModel
offline, or a GatewayChatModel for a live call (Week 3).

Query vectors are looked up, not computed: the retriever finds a question's vector in
data/fixtures/e5_vectors.json by the hash of its normalized text, and that fixture only holds the
questions of data/cases.jsonl (the eight paired cases and the diagnostic cases). Any other wording raises
UncachedQuestion before anything is sent. Week 3 replaces this lookup with a live embedding step.

    python -m week2_hw03 handoff        the supplied fixture data/fixtures/week1_handoff.json, offline
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .booking import scoped_question
from .config import DATA
from .index import Index
from .normalize import normalize_search_text
from .ranking import retrieve

POLICY_INTENTS = ("booking_policy", "room_rules")
HANDOFF_FIXTURE = DATA / "fixtures" / "week1_handoff.json"


class UncachedQuestion(LookupError):
    """The question's wording has no staff query vector, so it cannot be retrieved offline."""


@dataclass
class PolicyAnswer:
    status: str                    # answered | insufficient_evidence | error
    answer: str                    # the only text the user may see ("" for an error)
    validator: str                 # accepted | insufficient:<reason> | rejected:<kind>
    scope: str
    booking_id: str | None
    packed: list[str] = field(default_factory=list)
    claims: list[dict] = field(default_factory=list)
    called: bool = False
    usage: dict | None = None


def has_cached_vector(index: Index, question: str) -> bool:
    return index.embedder.has("query", normalize_search_text(question))


def answer_policy_question(message: str, intake: dict, as_of: str, client, *, data=None,
                           index: Index | None = None) -> PolicyAnswer:
    from .answer import answer_question
    from .packer import candidates_from_index, pack
    from .runner import Data, validator_of

    if intake.get("intent") not in POLICY_INTENTS:
        raise ValueError(f"intent {intake.get('intent')!r} is not a policy question; the Week 1 assistant handles it")
    if intake.get("missing_fields"):
        raise ValueError(f"ask the user for {', '.join(intake['missing_fields'])} first")
    data = data or Data()
    index = index or Index(data=data.root)
    case = {"case_id": "week1-handoff", "question": message, "as_of": as_of,
            "scope": intake.get("room_id") or "campus", "booking_id": intake.get("booking_id")}
    scoped = scoped_question(case, data.bookings)
    if not has_cached_vector(index, scoped.question):
        raise UncachedQuestion("no cached query vector for this wording; offline, only the questions of "
                               "data/cases.jsonl can be retrieved")
    candidates = retrieve(index, scoped.question, scoped.as_of, scoped.scope)["candidates"]
    packet = pack(candidates_from_index(index, candidates))
    run = answer_question(client, scoped, packet, data.section_facts)
    result = run.result
    return PolicyAnswer(status=result.status, answer="" if result.status == "error" else result.answer,
                        validator=validator_of(result), scope=scoped.scope,
                        booking_id=scoped.booking.booking_id if scoped.booking else None, packed=packet.ids(),
                        claims=[{"fact": c.fact, "value": c.value} for c in getattr(result, "claims", [])],
                        called=run.called, usage=run.usage)
