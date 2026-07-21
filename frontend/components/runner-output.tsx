"use client";

import { ArrowRightLeft, ListTree, RefreshCw, Wrench } from "lucide-react";
import type { AgentEvent } from "@/lib/types";
import { PanelSection } from "./panel-section";

function EventRow({ event }: { event: AgentEvent }) {
  switch (event.type) {
    case "handoff":
      return (
        <div className="flex items-center gap-2 py-1.5 text-xs">
          <ArrowRightLeft className="h-3.5 w-3.5 shrink-0 text-purple-600" />
          <span className="text-zinc-700">{event.content}</span>
        </div>
      );
    case "tool_call":
      return (
        <div className="flex items-center gap-2 py-1.5 text-xs">
          <Wrench className="h-3.5 w-3.5 shrink-0 text-amber-600" />
          <span className="text-zinc-700">
            <span className="font-medium">{event.agent}</span> called{" "}
            <code className="rounded bg-gray-100 px-1">{event.content}</code>
          </span>
        </div>
      );
    case "tool_output":
      return (
        <div className="flex items-start gap-2 py-1.5 text-xs">
          <Wrench className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-600" />
          <span className="break-words text-zinc-500">{event.content}</span>
        </div>
      );
    case "context_update": {
      const changes = (event.metadata?.changes ?? {}) as Record<string, unknown>;
      return (
        <div className="flex items-start gap-2 py-1.5 text-xs">
          <RefreshCw className="mt-0.5 h-3.5 w-3.5 shrink-0 text-blue-600" />
          <span className="text-zinc-500">
            Context updated:{" "}
            {Object.entries(changes)
              .map(([k, v]) => `${k}=${String(v)}`)
              .join(", ")}
          </span>
        </div>
      );
    }
    default:
      return null;
  }
}

export function RunnerOutput({ runnerEvents }: { runnerEvents: AgentEvent[] }) {
  return (
    <PanelSection title="Event Log" icon={<ListTree className="h-4 w-4 text-blue-600" />}>
      {runnerEvents.length === 0 ? (
        <p className="text-xs text-zinc-400">No activity yet.</p>
      ) : (
        <div className="max-h-64 divide-y divide-gray-100 overflow-y-auto rounded-lg border border-gray-200 bg-white px-3">
          {runnerEvents.map((event) => (
            <EventRow key={event.id} event={event} />
          ))}
        </div>
      )}
    </PanelSection>
  );
}
