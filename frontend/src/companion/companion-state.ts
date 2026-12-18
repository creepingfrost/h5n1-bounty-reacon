export type CompanionState =
  | "idle"
  | "thinking"
  | "speaking"
  | "researching"
  | "finding"
  | "warning"
  | "success";

export type AgentEvent =
  | { type: "chat.started" }
  | { type: "chat.token"; text: string }
  | { type: "chat.completed" }
  | { type: "research.started"; task?: string }
  | { type: "finding.detected"; findingId: string }
  | { type: "agent.warning"; message: string }
  | { type: "agent.error"; message: string }
  | { type: "task.completed"; taskId: string }
  | { type: "agent.idle" };

export function companionStateFor(event: AgentEvent): CompanionState {
  switch (event.type) {
    case "chat.started": return "thinking";
    case "chat.token": return "speaking";
    case "chat.completed": return "idle";
    case "research.started": return "researching";
    case "finding.detected": return "finding";
    case "agent.warning":
    case "agent.error": return "warning";
    case "task.completed": return "success";
    case "agent.idle": return "idle";
  }
}

export const COMPANION_CLIPS: Record<CompanionState, string[]> = {
  idle: ["Idle", "Idle_Blink"],
  thinking: ["Thinking", "Think"],
  speaking: ["Talk", "Speaking"],
  researching: ["Research", "Observe"],
  finding: ["Alert", "Found"],
  warning: ["Warning", "Concern"],
  success: ["Celebrate", "Victory"],
};
