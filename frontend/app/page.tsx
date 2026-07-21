"use client";

import { useEffect, useState } from "react";
import { sendMessage, startConversation } from "@/lib/api";
import type { ConversationSnapshot } from "@/lib/types";
import { AgentPanel } from "@/components/agent-panel";
import { ChatPanel } from "@/components/chat-panel";

export default function Home() {
  const [snapshot, setSnapshot] = useState<ConversationSnapshot | null>(null);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    startConversation()
      .then(setSnapshot)
      .catch((err) => setError(err.message ?? "Failed to start conversation"));
  }, []);

  async function handleSend(text: string) {
    if (!snapshot) return;
    setIsSending(true);
    setError(null);
    try {
      const next = await sendMessage(snapshot.conversation_id, text);
      setSnapshot(next);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setIsSending(false);
    }
  }

  if (error && !snapshot) {
    return (
      <main className="flex h-screen items-center justify-center bg-gray-100 p-6">
        <div className="max-w-md rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
          <p className="font-medium">Couldn&apos;t reach the backend.</p>
          <p className="mt-1">{error}</p>
          <p className="mt-2 text-xs text-red-500">
            Make sure the backend is running at NEXT_PUBLIC_API_BASE_URL and GROQ_API_KEY is set.
          </p>
        </div>
      </main>
    );
  }

  if (!snapshot) {
    return (
      <main className="flex h-screen items-center justify-center bg-gray-100">
        <p className="text-sm text-zinc-400">Starting conversation…</p>
      </main>
    );
  }

  return (
    <main className="flex h-screen flex-col gap-4 bg-gray-100 p-4 md:flex-row">
      <ChatPanel messages={snapshot.messages} onSend={handleSend} isSending={isSending} />
      <AgentPanel
        agents={snapshot.agents}
        currentAgent={snapshot.current_agent}
        events={snapshot.events}
        guardrails={snapshot.guardrails}
        context={snapshot.context}
      />
      {error && (
        <div className="fixed bottom-4 left-1/2 -translate-x-1/2 rounded-lg border border-red-200 bg-red-50 px-4 py-2 text-xs text-red-700 shadow-lg">
          {error}
        </div>
      )}
    </main>
  );
}
