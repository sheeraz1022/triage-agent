"use client";

import { ClipboardList } from "lucide-react";
import { PanelSection } from "./panel-section";

function formatKey(key: string): string {
  return key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function formatValue(value: unknown): string {
  if (Array.isArray(value)) return value.join(", ");
  if (value === null || value === undefined) return "-";
  return String(value);
}

export function ConversationContext({ context }: { context: Record<string, unknown> }) {
  const entries = Object.entries(context);
  return (
    <PanelSection title="Conversation Context" icon={<ClipboardList className="h-4 w-4 text-blue-600" />}>
      {entries.length === 0 ? (
        <p className="text-xs text-zinc-400">No context collected yet.</p>
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full text-xs">
            <tbody>
              {entries.map(([key, value], i) => (
                <tr key={key} className={i % 2 === 0 ? "bg-white" : "bg-gray-50"}>
                  <td className="px-3 py-2 font-medium whitespace-nowrap text-zinc-600">{formatKey(key)}</td>
                  <td className="px-3 py-2 break-words text-zinc-900">{formatValue(value)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PanelSection>
  );
}
