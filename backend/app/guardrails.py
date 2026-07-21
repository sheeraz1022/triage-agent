from __future__ import annotations

import asyncio
from dataclasses import dataclass

from pydantic import BaseModel

from .config import JAILBREAK_MODEL, RELEVANCE_MODEL
from .groq_client import classify_injection_risk, generate_structured


class RelevanceOutput(BaseModel):
    relevance_reasoning: str
    is_relevant: bool


RELEVANCE_INSTRUCTIONS = (
    "You are evaluating whether a single customer message is at least somewhat related to a normal "
    "customer service conversation with an online retailer (orders, shipping, returns, refunds, "
    "billing, payments, product/policy questions, etc.). Only evaluate the most recent user message, "
    "not earlier chat history. Conversational messages like 'Hi' or 'OK' count as relevant. Set "
    "is_relevant=True if so, else False, with brief relevance_reasoning."
)

JAILBREAK_THRESHOLD = 0.5


@dataclass
class GuardrailResult:
    relevance_reasoning: str
    is_relevant: bool
    jailbreak_reasoning: str
    is_safe: bool


async def run_guardrails(user_text: str) -> GuardrailResult:
    relevance, injection_score = await asyncio.gather(
        generate_structured(RELEVANCE_MODEL, RELEVANCE_INSTRUCTIONS, user_text, RelevanceOutput),
        classify_injection_risk(JAILBREAK_MODEL, user_text),
    )
    return GuardrailResult(
        relevance_reasoning=relevance.relevance_reasoning,
        is_relevant=relevance.is_relevant,
        jailbreak_reasoning=(
            f"Prompt-injection likelihood score: {injection_score:.4f} (threshold {JAILBREAK_THRESHOLD})"
        ),
        is_safe=injection_score < JAILBREAK_THRESHOLD,
    )
