"use client";

import { ShieldAlert, ShieldCheck } from "lucide-react";
import type { GuardrailCheck } from "@/lib/types";
import { PanelSection } from "./panel-section";

export function Guardrails({
  guardrails,
  inputGuardrails,
}: {
  guardrails: GuardrailCheck[];
  inputGuardrails: string[];
}) {
  const latestByName = new Map<string, GuardrailCheck>();
  for (const g of guardrails) {
    latestByName.set(g.name, g);
  }

  return (
    <PanelSection title="Guardrails" icon={<ShieldCheck className="h-4 w-4 text-blue-600" />}>
      {inputGuardrails.length === 0 ? (
        <p className="text-xs text-zinc-400">No guardrails configured.</p>
      ) : (
        <div className="flex flex-wrap gap-2">
          {inputGuardrails.map((name) => {
            const result = latestByName.get(name);
            const passed = result?.passed ?? true;
            return (
              <div
                key={name}
                title={result?.reasoning ?? "Not yet evaluated"}
                className={`flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${
                  passed
                    ? "border-green-200 bg-green-50 text-green-700"
                    : "border-red-200 bg-red-50 text-red-700"
                }`}
              >
                {passed ? <ShieldCheck className="h-3 w-3" /> : <ShieldAlert className="h-3 w-3" />}
                {name}
              </div>
            );
          })}
        </div>
      )}
    </PanelSection>
  );
}
