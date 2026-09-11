"""Fail-closed support triage policy; intentionally independent of a platform SDK."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Decision(str, Enum):
    """Only actions the v0 support runtime may produce."""

    ignore = "ignore"
    draft = "draft"
    escalate = "escalate"


@dataclass(frozen=True)
class IncomingMessage:
    """Minimal normalized message; message body is never persisted by this layer."""

    platform: str
    chat_id: str
    message_id: str
    sender_id: str
    text: str
    is_incoming: bool
    is_private_chat: bool


@dataclass(frozen=True)
class TriageResult:
    """A support decision and its safe, inspectable reason."""

    decision: Decision
    reason: str


_MIRZA_MARKERS = ("میرزا", "mirza", "mirzabenevis")
_SUPPORT_MARKERS = (
    "کار نمی",
    "نرسید",
    "خطا",
    "مشکل",
    "فایل",
    "پرداخت",
    "شارژ",
    "صورت جلسه",
    "جزوه",
    "بات",
    "bot",
    "error",
    "file",
    "payment",
)
_URGENT_MARKERS = ("کلاهبرداری", "برداشت", "امنیت", "حسابم", "فوری")


def triage(message: IncomingMessage) -> TriageResult:
    """Classify only high-confidence Mirza support without an LLM call.

    A personal account receives many non-product messages. Requiring an incoming
    private message plus one product and one support marker keeps v0 quiet by
    design. Financial/security concerns are escalated, never drafted.
    """
    if not message.is_incoming:
        return TriageResult(Decision.ignore, "not_incoming")
    if not message.is_private_chat:
        return TriageResult(Decision.ignore, "not_private")
    normalized = message.text.casefold()
    if not any(marker in normalized for marker in _MIRZA_MARKERS):
        return TriageResult(Decision.ignore, "no_mirza_reference")
    if any(marker in normalized for marker in _URGENT_MARKERS):
        return TriageResult(Decision.escalate, "financial_or_security_concern")
    if not any(marker in normalized for marker in _SUPPORT_MARKERS):
        return TriageResult(Decision.ignore, "no_support_signal")
    return TriageResult(Decision.draft, "high_confidence_mirza_support")
