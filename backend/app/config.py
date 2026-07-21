import os

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError(
        "GROQ_API_KEY is not set. Copy backend/.env.example to backend/.env "
        "and fill in your Groq API key."
    )

AGENT_MODEL = "qwen/qwen3.6-27b"
RELEVANCE_MODEL = "qwen/qwen3.6-27b"
JAILBREAK_MODEL = "meta-llama/llama-prompt-guard-2-86m"

MAX_TOOL_CALLS_PER_TURN = 8
MAX_HANDOFFS_PER_TURN = 3
MAX_MODEL_ITERATIONS_PER_TURN = 12
