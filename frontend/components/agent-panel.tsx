"use client";

import { Bot } from "lucide-react";
import type { Agent, AgentEvent, GuardrailCheck } from "@/lib/types";
import { AgentsList } from "./agents-list";
import { ConversationContext } from "./conversation-context";
import { Guardrails } from "./guardrails";
import { RunnerOutput } from "./runner-output";

interface AgentPanelProps {
  agents: Agent[];
  currentAgent: string;
  events: AgentEvent[];
  guardrails: GuardrailCheck[];
  context: Record<string, unknown>;
}

export function AgentPanel({ agents, currentAgent, events, guardrails, context }: AgentPanelProps) {
  const activeAgent = agents.find((a) => a.name === currentAgent);
  const runnerEvents = events.filter((e) => e.type !== "message");

  return (
    <div className="flex h-full w-full flex-col overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm md:w-3/5">
      <div className="flex h-12 items-center gap-3 rounded-t-xl bg-blue-600 px-4 text-white shadow-sm">
        <Bot className="h-5 w-5" />
        <h1 className="text-sm font-semibold sm:text-base">Agent View</h1>
        <span className="ml-auto text-xs font-light tracking-wide opacity-80">ShopDemo Co.</span>
      </div>
      <div className="flex-1 overflow-y-auto bg-gray-50/50 p-6">
        <AgentsList agents={agents} currentAgent={currentAgent} />
        <ConversationContext context={context} />
        <Guardrails guardrails={guardrails} inputGuardrails={activeAgent?.input_guardrails ?? []} />
        <RunnerOutput runnerEvents={runnerEvents} />
      </div>
    </div>
  );
}
