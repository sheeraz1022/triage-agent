import type { ConversationSnapshot } from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

async function handleResponse(res: Response): Promise<ConversationSnapshot> {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail ?? detail;
    } catch {
      // ignore JSON parse failure, fall back to statusText
    }
    throw new Error(detail);
  }
  return res.json();
}

export async function startConversation(): Promise<ConversationSnapshot> {
  const res = await fetch(`${API_BASE_URL}/api/chat/start`, { method: "POST" });
  return handleResponse(res);
}

export async function sendMessage(conversationId: string, message: string): Promise<ConversationSnapshot> {
  const res = await fetch(`${API_BASE_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ conversation_id: conversationId, message }),
  });
  return handleResponse(res);
}
