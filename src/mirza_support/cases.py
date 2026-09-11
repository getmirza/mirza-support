"""Draft-only case records for a founder to review before responding."""

from __future__ import annotations

from dataclasses import dataclass

from .policy import IncomingMessage, TriageResult


@dataclass(frozen=True)
class SupportCase:
    """Minimal case record; never includes raw attachment or transcript data."""

    platform: str
    chat_id: str
    message_id: str
    sender_id: str
    triage_reason: str
    state: str = "awaiting_draft"


def make_case(message: IncomingMessage, result: TriageResult) -> SupportCase:
    """Create a reviewable case only after the policy chose draft/escalate."""
    if result.decision == "ignore":
        raise ValueError("ignore decisions must not create support cases")
    state = "needs_human" if result.decision == "escalate" else "awaiting_draft"
    return SupportCase(
        platform=message.platform,
        chat_id=message.chat_id,
        message_id=message.message_id,
        sender_id=message.sender_id,
        triage_reason=result.reason,
        state=state,
    )
