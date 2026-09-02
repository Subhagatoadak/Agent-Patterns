"""Shared inter-agent messaging helpers.

Every pattern where agents talk to each other (swarm/mesh/orchestrator/
router/debate) ends up hand-rolling the same two things: a running
`num_agent_messages` counter, and a "here's what your peers said" text block
fed into the next agent's prompt. `MessageLog` gives every pattern one
shared implementation of both instead of five slightly different ones.

Also shared: `extract_after_prefix`, for the 'PREFIX: <payload>' convention
used throughout these patterns (SUBTASK:, ASSIGN:, DRAFT:, REVISE:, ...).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class AgentMessage:
    sender: str
    content: str
    label: str = "result"  # e.g. "subtask" -> "result", "draft" -> "critique"


class MessageLog:
    """Accumulates inter-agent messages for one pattern run.

    `post()` both records the message (for `num_agent_messages`) and returns
    it; `render()` turns the whole log into the shared-context text block
    handed to an aggregator/critic/judge agent.
    """

    def __init__(self) -> None:
        self.messages: list[AgentMessage] = []

    def post(self, sender: str, content: str, label: str = "result") -> AgentMessage:
        msg = AgentMessage(sender=sender, content=content, label=label)
        self.messages.append(msg)
        return msg

    @property
    def count(self) -> int:
        return len(self.messages)

    def render(self) -> str:
        return "\n".join(f"[{m.sender}] {m.label}: {m.content}" for m in self.messages)


def extract_after_prefix(text: str, prefix: str) -> str:
    """Return the payload after `prefix` in `text`, or the stripped whole
    text if `prefix` isn't present (a graceful fallback, not an error - a
    model that forgets the exact prefix still produces a usable answer)."""
    return text.split(prefix, 1)[1].strip() if prefix in text else text.strip()
