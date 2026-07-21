"use client";

import { Bot, Send, User } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import type { Message } from "@/lib/types";

interface ChatPanelProps {
  messages: Message[];
  onSend: (text: string) => void;
  isSending: boolean;
}

export function ChatPanel({ messages, onSend, isSending }: ChatPanelProps) {
  const [input, setInput] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || isSending) return;
    onSend(text);
    setInput("");
  }

  return (
    <div className="flex h-full w-full flex-col overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm md:w-2/5">
      <div className="flex h-12 items-center gap-2 rounded-t-xl border-b border-gray-200 px-4">
        <h2 className="text-sm font-semibold text-zinc-800">Customer Chat</h2>
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {messages.length === 0 && (
          <p className="text-xs text-zinc-400">
            Say hello, or try &ldquo;where is my order ORD-1001?&rdquo;
          </p>
        )}
        {messages.map((m) => (
          <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`flex max-w-[85%] items-start gap-2 ${m.role === "user" ? "flex-row-reverse" : ""}`}>
              <div
                className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full ${
                  m.role === "user" ? "bg-zinc-200 text-zinc-600" : "bg-blue-100 text-blue-700"
                }`}
              >
                {m.role === "user" ? <User className="h-3.5 w-3.5" /> : <Bot className="h-3.5 w-3.5" />}
              </div>
              <div>
                {m.role === "assistant" && m.agent && (
                  <div className="mb-1 text-[10px] font-medium tracking-wide text-blue-600 uppercase">
                    {m.agent}
                  </div>
                )}
                <div
                  className={`rounded-2xl px-3 py-2 text-sm whitespace-pre-wrap ${
                    m.role === "user" ? "bg-blue-600 text-white" : "bg-gray-100 text-zinc-800"
                  }`}
                >
                  {m.content}
                </div>
              </div>
            </div>
          </div>
        ))}
        {isSending && <div className="pl-8 text-xs text-zinc-400">Agent is typing…</div>}
        <div ref={bottomRef} />
      </div>
      <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t border-gray-200 p-3">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about an order, return, refund…"
          className="flex-1 rounded-full border border-gray-300 bg-white px-4 py-2 text-sm text-zinc-900 outline-none placeholder:text-zinc-400 focus:border-blue-500"
          disabled={isSending}
        />
        <button
          type="submit"
          disabled={isSending || !input.trim()}
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-blue-600 text-white disabled:opacity-40"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </div>
  );
}
