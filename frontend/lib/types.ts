export type EventType = "message" | "handoff" | "tool_call" | "tool_output" | "context_update";

export interface AgentEvent {
  id: string;
  type: EventType;
  agent: string;
  content: string;
  timestamp: number;
  metadata?: {
    source_agent?: string;
    target_agent?: string;
    tool_args?: Record<string, unknown>;
    tool_result?: unknown;
    changes?: Record<string, unknown>;
  };
}

export interface GuardrailCheck {
  id: string;
  name: string;
  input: string;
  reasoning: string;
  passed: boolean;
  timestamp: number;
}

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  agent?: string;
  timestamp: number;
}

export interface Agent {
  name: string;
  description: string;
  handoffs: string[];
  tools: string[];
  input_guardrails: string[];
}

export interface ConversationSnapshot {
  conversation_id: string;
  current_agent: string;
  agents: Agent[];
  messages: Message[];
  events: AgentEvent[];
  guardrails: GuardrailCheck[];
  context: Record<string, unknown>;
}
