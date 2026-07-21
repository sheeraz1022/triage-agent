from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel

EventType = Literal["message", "handoff", "tool_call", "tool_output", "context_update"]


class AgentEvent(BaseModel):
    id: str
    type: EventType
    agent: str
    content: str
    metadata: Optional[dict[str, Any]] = None
    timestamp: float


class GuardrailCheck(BaseModel):
    id: str
    name: str
    input: str
    reasoning: str
    passed: bool
    timestamp: float


class Message(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    agent: Optional[str] = None
    timestamp: float


class AgentInfo(BaseModel):
    name: str
    description: str
    handoffs: list[str]
    tools: list[str]
    input_guardrails: list[str]


class ChatRequest(BaseModel):
    conversation_id: str
    message: str


class ConversationSnapshot(BaseModel):
    conversation_id: str
    current_agent: str
    agents: list[AgentInfo]
    messages: list[Message]
    events: list[AgentEvent]
    guardrails: list[GuardrailCheck]
    context: dict[str, Any]
