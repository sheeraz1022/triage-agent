from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

from .agents import TRIAGE_AGENT
from .context import OrderSupportContext, create_initial_context
from .schemas import AgentEvent, GuardrailCheck, Message


@dataclass
class ConversationState:
    contents: list[dict[str, Any]] = field(default_factory=list)
    context: OrderSupportContext = field(default_factory=create_initial_context)
    current_agent_name: str = TRIAGE_AGENT.name
    messages: list[Message] = field(default_factory=list)
    events: list[AgentEvent] = field(default_factory=list)
    guardrails: list[GuardrailCheck] = field(default_factory=list)


_CONVERSATIONS: dict[str, ConversationState] = {}


def create_conversation() -> tuple[str, ConversationState]:
    conversation_id = uuid4().hex
    state = ConversationState()
    _CONVERSATIONS[conversation_id] = state
    return conversation_id, state


def get_conversation(conversation_id: str) -> ConversationState | None:
    return _CONVERSATIONS.get(conversation_id)
