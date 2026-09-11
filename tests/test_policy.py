import unittest

from mirza_support.cases import make_case
from mirza_support.policy import Decision, IncomingMessage, triage


def message(text: str, *, incoming: bool = True, private: bool = True) -> IncomingMessage:
    return IncomingMessage(
        platform="telegram",
        chat_id="chat",
        message_id="message",
        sender_id="sender",
        text=text,
        is_incoming=incoming,
        is_private_chat=private,
    )


class SupportPolicyTests(unittest.TestCase):
    def test_unrelated_personal_message_is_ignored(self) -> None:
        result = triage(message("سلام، فردا می‌بینمت؟"))
        self.assertEqual(result.decision, Decision.ignore)
        self.assertEqual(result.reason, "no_mirza_reference")

    def test_high_confidence_mirza_problem_creates_draft(self) -> None:
        result = triage(message("میرزا فایلم را نرسانده، مشکل چیست؟"))
        self.assertEqual(result.decision, Decision.draft)
        self.assertEqual(make_case(message("میرزا فایلم را نرسانده"), result).state, "awaiting_draft")

    def test_payment_and_security_message_escalates(self) -> None:
        result = triage(message("میرزا پرداخت من را برداشت کرده، فوری بررسی کنید"))
        self.assertEqual(result.decision, Decision.escalate)
        self.assertEqual(make_case(message("میرزا پرداخت من"), result).state, "needs_human")

    def test_group_and_outgoing_messages_are_ignored(self) -> None:
        self.assertEqual(triage(message("میرزا فایل", private=False)).decision, Decision.ignore)
        self.assertEqual(triage(message("میرزا فایل", incoming=False)).decision, Decision.ignore)
