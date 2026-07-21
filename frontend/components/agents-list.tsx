"use client";

import { Bot } from "lucide-react";
import type { Agent } from "@/lib/types";
import { Badge } from "./ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "./ui/card";
import { PanelSection } from "./panel-section";

export function AgentsList({ agents, currentAgent }: { agents: Agent[]; currentAgent: string }) {
  const activeAgent = agents.find((a) => a.name === currentAgent);

  return (
    <PanelSection title="Available Agents" icon={<Bot className="h-4 w-4 text-blue-600" />}>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
        {agents.map((agent) => {
          const isActive = agent.name === currentAgent;
          const reachable = isActive || activeAgent?.handoffs.includes(agent.name);
          return (
            <Card
              key={agent.name}
              className={`h-[130px] transition-all ${
                reachable ? "" : "pointer-events-none opacity-50 grayscale"
              } ${isActive ? "ring-1 ring-blue-500 shadow-md" : ""}`}
            >
              <CardHeader>
                <CardTitle>{agent.name}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs font-light text-zinc-500">{agent.description}</p>
                {isActive && <Badge className="mt-2 bg-blue-600 text-white">Active</Badge>}
              </CardContent>
            </Card>
          );
        })}
      </div>
    </PanelSection>
  );
}
