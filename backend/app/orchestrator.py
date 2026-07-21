"""The "Runner": drives one conversation turn end-to-end -- guardrails, then
the agent loop (tool calls, handoffs, context updates) until a final reply.
"""

from __future__ import annotations

import time
from uuid import uuid4

from . import groq_client
from .agents import AGENTS_BY_KEY, AGENTS_BY_NAME
from .config import (
    AGENT_MODEL,
    MAX_HANDOFFS_PER_TURN,
    MAX_MODEL_ITERATIONS_PER_TURN,
    MAX_TOOL_CALLS_PER_TURN,
)
from .context import public_context
from .guardrails import run_guardrails
from .schemas import AgentEvent, GuardrailCheck, Message
from .store import ConversationState
from .tools import TOOLS


def _now_ms() -> float:
    return time.time() * 1000


async def _run_guardrails(state: ConversationState, user_text: str) -> bool:
    """Run relevance (qwen) and jailbreak (prompt-guard) checks concurrently, each on its own
    separately rate-limited Groq model."""
    result = await run_guardrails(user_text)
    timestamp = _now_ms()
    checks = [
        GuardrailCheck(
            id=uuid4().hex,
            name="Relevance Guardrail",
            input=user_text,
            reasoning=result.relevance_reasoning,
            passed=result.is_relevant,
            timestamp=timestamp,
        ),
        GuardrailCheck(
            id=uuid4().hex,
            name="Jailbreak Guardrail",
            input=user_text,
            reasoning=result.jailbreak_reasoning,
            passed=result.is_safe,
            timestamp=timestamp,
        ),
    ]
    state.guardrails = checks
    return all(c.passed for c in checks)


async def run_turn(state: ConversationState, user_text: str) -> None:
    state.messages.append(
        Message(id=uuid4().hex, role="user", content=user_text, timestamp=_now_ms())
    )

    passed = await _run_guardrails(state, user_text)
    if not passed:
        refusal = (
            "Sorry, I can only help with questions related to your orders, shipping, returns, "
            "billing, or store policies."
        )
        state.messages.append(
            Message(
                id=uuid4().hex,
                role="assistant",
                content=refusal,
                agent=state.current_agent_name,
                timestamp=_now_ms(),
            )
        )
        return

    state.contents.append(groq_client.user_content(user_text))

    agent = AGENTS_BY_NAME[state.current_agent_name]
    previous_context = public_context(state.context)
    tool_calls_used = 0
    handoffs_used = 0

    for _ in range(MAX_MODEL_ITERATIONS_PER_TURN):
        handoff_targets = [AGENTS_BY_NAME[n].key for n in agent.handoffs]
        tools_config = groq_client.build_tools_config(agent.tools, handoff_targets)
        result = await groq_client.call_model(
            AGENT_MODEL, agent.instructions(state.context), state.contents, tools_config
        )
        state.contents.append(result.assistant_message)

        if not result.function_calls:
            text = result.text or "I'm not sure how to help with that -- could you rephrase?"
            state.messages.append(
                Message(id=uuid4().hex, role="assistant", content=text, agent=agent.name, timestamp=_now_ms())
            )
            state.events.append(
                AgentEvent(id=uuid4().hex, type="message", agent=agent.name, content=text, timestamp=_now_ms())
            )
            state.current_agent_name = agent.name
            return

        response_parts = []
        next_agent = None

        for call_id, name, args in result.function_calls:
            if name.startswith("transfer_to_"):
                target_key = name[len("transfer_to_") :]
                target_agent = AGENTS_BY_KEY.get(target_key)
                if target_agent and handoffs_used < MAX_HANDOFFS_PER_TURN:
                    handoffs_used += 1
                    state.events.append(
                        AgentEvent(
                            id=uuid4().hex,
                            type="handoff",
                            agent=agent.name,
                            content=f"{agent.name} -> {target_agent.name}",
                            metadata={"source_agent": agent.name, "target_agent": target_agent.name},
                            timestamp=_now_ms(),
                        )
                    )
                    response_parts.append(
                        groq_client.tool_result_message(call_id, name, f"Transferred to {target_agent.name}.")
                    )
                    next_agent = target_agent
                else:
                    response_parts.append(
                        groq_client.tool_result_message(
                            call_id, name, "Handoff unavailable or limit reached for this turn; respond directly instead."
                        )
                    )
                continue

            if tool_calls_used >= MAX_TOOL_CALLS_PER_TURN:
                response_parts.append(
                    groq_client.tool_result_message(call_id, name, "Tool call limit reached for this turn.")
                )
                continue

            tool_spec = TOOLS.get(name)
            if not tool_spec:
                response_parts.append(groq_client.tool_result_message(call_id, name, f"Unknown tool '{name}'."))
                continue

            tool_calls_used += 1
            state.events.append(
                AgentEvent(
                    id=uuid4().hex,
                    type="tool_call",
                    agent=agent.name,
                    content=name,
                    metadata={"tool_args": args},
                    timestamp=_now_ms(),
                )
            )
            tool_result = tool_spec.func(state.context, **args)
            state.events.append(
                AgentEvent(
                    id=uuid4().hex,
                    type="tool_output",
                    agent=agent.name,
                    content=str(tool_result),
                    metadata={"tool_result": tool_result},
                    timestamp=_now_ms(),
                )
            )
            response_parts.append(groq_client.tool_result_message(call_id, name, tool_result))

            new_context = public_context(state.context)
            changes = {k: v for k, v in new_context.items() if previous_context.get(k) != v}
            if changes:
                state.events.append(
                    AgentEvent(
                        id=uuid4().hex,
                        type="context_update",
                        agent=agent.name,
                        content="",
                        metadata={"changes": changes},
                        timestamp=_now_ms(),
                    )
                )
                previous_context = new_context

        state.contents.extend(response_parts)

        if next_agent is not None:
            agent = next_agent
            state.current_agent_name = agent.name

    # Safety valve: the model never produced a final text reply within the iteration cap.
    fallback = "I'm still working on that -- could you tell me a bit more about what you need?"
    state.messages.append(
        Message(id=uuid4().hex, role="assistant", content=fallback, agent=agent.name, timestamp=_now_ms())
    )
    state.events.append(
        AgentEvent(id=uuid4().hex, type="message", agent=agent.name, content=fallback, timestamp=_now_ms())
    )
    state.current_agent_name = agent.name
