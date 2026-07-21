"""Thin wrapper around the Groq API (OpenAI-compatible chat completions): a
shared async client, a structured-output helper (used by the guardrail
classifiers), and a manual function-calling step (used by the agent
orchestration loop).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Type, TypeVar

from groq import AsyncGroq, BadRequestError
from pydantic import BaseModel, ValidationError

from .config import GROQ_API_KEY
from .tools import ToolSpec

_client: AsyncGroq | None = None


def get_client() -> AsyncGroq:
    global _client
    if _client is None:
        _client = AsyncGroq(api_key=GROQ_API_KEY)
    return _client


T = TypeVar("T", bound=BaseModel)


_JSON_TYPE_PLACEHOLDERS = {
    "string": "<string>",
    "boolean": "<true|false>",
    "integer": "<integer>",
    "number": "<number>",
}


def _example_payload(schema: Type[BaseModel]) -> dict[str, str]:
    properties = schema.model_json_schema().get("properties", {})
    return {name: _JSON_TYPE_PLACEHOLDERS.get(prop.get("type"), "<value>") for name, prop in properties.items()}


_JSON_OBJECT_ATTEMPTS = 3


async def _generate_json_object(model: str, system_instruction: str, user_text: str, schema: Type[T]) -> T:
    # Plain JSON mode plus a filled-in example, for models that don't support (or
    # unreliably honor) strict json_schema mode. Showing an example with the actual
    # field names avoids the model echoing the schema *definition* back verbatim.
    instruction = (
        f"{system_instruction}\n\nRespond with ONLY a JSON object with your answer, in exactly this shape "
        f"(replace each placeholder with your actual answer, do not repeat the placeholders): "
        f"{json.dumps(_example_payload(schema))}"
    )
    last_error: Exception | None = None
    for _ in range(_JSON_OBJECT_ATTEMPTS):
        try:
            response = await get_client().chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": instruction},
                    {"role": "user", "content": user_text},
                ],
                response_format={"type": "json_object"},
                temperature=0,
            )
            return schema.model_validate_json(response.choices[0].message.content)
        except (BadRequestError, json.JSONDecodeError, ValidationError) as exc:
            # Groq's own guided-JSON decoding can itself fail to produce valid JSON
            # (empty/malformed generation), independent of our own parsing -- retry.
            last_error = exc
    raise last_error


async def generate_structured(model: str, system_instruction: str, user_text: str, schema: Type[T]) -> T:
    """Run a single-turn call and parse the response into the given Pydantic schema."""
    messages = [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": user_text},
    ]
    try:
        response = await get_client().chat.completions.create(
            model=model,
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {"name": schema.__name__, "schema": schema.model_json_schema()},
            },
            temperature=0,
        )
    except BadRequestError:
        # Model doesn't support json_schema mode at all (e.g. llama-3.1-8b-instant).
        return await _generate_json_object(model, system_instruction, user_text, schema)

    content = response.choices[0].message.content
    try:
        return schema.model_validate_json(content)
    except (json.JSONDecodeError, ValidationError):
        # Model accepted json_schema mode but the output didn't actually validate; retry
        # with plain JSON mode plus an explicit shape instruction.
        return await _generate_json_object(model, system_instruction, user_text, schema)


@dataclass
class ModelTurnResult:
    text: str | None
    function_calls: list[tuple[str, str, dict[str, Any]]]  # (tool_call_id, name, args)
    assistant_message: dict[str, Any]


def _tool_to_function_dict(tool: ToolSpec) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters,
        },
    }


def build_tools_config(tool_specs: list[ToolSpec], handoff_names: list[str]) -> list[dict[str, Any]]:
    declarations = [_tool_to_function_dict(t) for t in tool_specs]
    for target in handoff_names:
        declarations.append(
            {
                "type": "function",
                "function": {
                    "name": f"transfer_to_{target}",
                    "description": f"Transfer the conversation to the {target.replace('_', ' ')}.",
                    "parameters": {"type": "object", "properties": {}},
                },
            }
        )
    return declarations


async def call_model(
    model: str,
    system_instruction: str,
    contents: list[dict[str, Any]],
    tools: list[dict[str, Any]],
) -> ModelTurnResult:
    messages = [{"role": "system", "content": system_instruction}, *contents]
    response = await get_client().chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )
    message = response.choices[0].message

    function_calls: list[tuple[str, str, dict[str, Any]]] = []
    tool_calls_out: list[dict[str, Any]] | None = None
    if message.tool_calls:
        tool_calls_out = []
        for tc in message.tool_calls:
            tool_calls_out.append(
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.function.name, "arguments": tc.function.arguments},
                }
            )
            try:
                args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            except json.JSONDecodeError:
                args = {}
            function_calls.append((tc.id, tc.function.name, args))

    assistant_message: dict[str, Any] = {"role": "assistant", "content": message.content}
    if tool_calls_out:
        assistant_message["tool_calls"] = tool_calls_out

    return ModelTurnResult(
        text=message.content,
        function_calls=function_calls,
        assistant_message=assistant_message,
    )


async def classify_injection_risk(model: str, user_text: str) -> float:
    """Run a bare classifier model (e.g. llama-prompt-guard) that returns a raw
    injection-probability score as its message content, not a chat response."""
    response = await get_client().chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": user_text}],
    )
    try:
        return float(response.choices[0].message.content)
    except (TypeError, ValueError):
        return 1.0  # fail closed: treat unparseable output as maximally suspicious


def tool_result_message(tool_call_id: str, name: str, result: Any) -> dict[str, Any]:
    return {"role": "tool", "tool_call_id": tool_call_id, "name": name, "content": str(result)}


def user_content(text: str) -> dict[str, Any]:
    return {"role": "user", "content": text}
