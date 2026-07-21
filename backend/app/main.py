from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .agents import ALL_AGENTS
from .context import public_context
from .orchestrator import run_turn
from .schemas import AgentInfo, ChatRequest, ConversationSnapshot
from .store import ConversationState, create_conversation, get_conversation

app = FastAPI(title="Order Support Multi-Agent Demo")

app.add_middleware(
    CORSMiddleware,
    # Next dev falls back to another port when 3000 is taken, so allow any localhost port;
    # Vercel prod/preview deployments always live under *.vercel.app; any subdomain of
    # sheerazai.org covers the custom domain (whatever prefix it ends up using).
    allow_origin_regex=r"http://localhost:\d+|https://[\w-]+\.vercel\.app|https://([\w-]+\.)*sheerazai\.org",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GUARDRAIL_NAMES = ["Relevance Guardrail", "Jailbreak Guardrail"]


def _agents_list() -> list[AgentInfo]:
    return [
        AgentInfo(
            name=a.name,
            description=a.description,
            handoffs=a.handoffs,
            tools=a.tool_names,
            input_guardrails=GUARDRAIL_NAMES,
        )
        for a in ALL_AGENTS
    ]


def _snapshot(conversation_id: str, state: ConversationState) -> ConversationSnapshot:
    return ConversationSnapshot(
        conversation_id=conversation_id,
        current_agent=state.current_agent_name,
        agents=_agents_list(),
        messages=state.messages,
        events=state.events,
        guardrails=state.guardrails,
        context=public_context(state.context),
    )


@app.post("/api/chat/start", response_model=ConversationSnapshot)
async def start_conversation() -> ConversationSnapshot:
    conversation_id, state = create_conversation()
    return _snapshot(conversation_id, state)


@app.post("/api/chat", response_model=ConversationSnapshot)
async def chat(request: ChatRequest) -> ConversationSnapshot:
    state = get_conversation(request.conversation_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Unknown conversation_id")
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="message must not be empty")
    try:
        await run_turn(state, request.message)
    except Exception as exc:  # surface Groq/API errors as a clean 502 instead of a bare 500
        raise HTTPException(status_code=502, detail=f"Upstream model error: {exc}") from exc
    return _snapshot(request.conversation_id, state)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}
