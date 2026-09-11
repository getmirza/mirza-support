# Mirza Support

Support assistant for the founder's personal Telegram/Bale accounts. It is
separate from the Mirza customer bot so a normal personal conversation is never
treated as a bot conversation.

## Safety contract

- Default decision is `ignore`; no response, no event, no model call.
- It only considers **incoming private messages** that strongly indicate both
  Mirza and a support problem.
- v0 is **draft-only**. It can create a case/draft or escalate, but it has no
  capability to send a message on the founder's behalf.
- It stores message identifiers and minimal routing metadata, not file contents
  or transcripts. Job context is fetched by ID from the AI Toolkit event API.

## Decision flow

```text
incoming personal message
  → deterministic safety gate
  → ignore | draft | escalate
  → optional cheap-model drafting (only after the gate)
  → founder approves and sends manually
```

The first production adapter must implement `IncomingMessage` normalization and
persist drafts. Auto-send requires a separate, explicit product decision and a
new safety review.

## Development

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
