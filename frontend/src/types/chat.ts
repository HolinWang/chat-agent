export type ChatDebug = Record<string, string | string[]>;

export type ChatResponse = {
  answer: string;
  intent: string;
  sources: string[];
  debug: ChatDebug;
};

export type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  intent?: string;
  sources?: string[];
  debug?: ChatDebug;
  streaming?: boolean;
  steps?: string[];
  analysisData?: Record<string, unknown>;
  actions?: { label: string; type: string; icon?: string }[];
};

export type AgUiEvent =
  | { type: "RUN_STARTED"; threadId?: string }
  | { type: "RUN_FINISHED"; threadId?: string }
  | { type: "RUN_ERROR"; message?: string }
  | { type: "STATE_SNAPSHOT"; snapshot: Record<string, unknown> }
  | { type: "STEP_STARTED"; step: { id: string; name?: string } }
  | { type: "STEP_FINISHED"; step: { id: string } }
  | { type: "TOOL_CALL_START"; toolCallId: string; toolCallName: string }
  | { type: "TOOL_CALL_ARGS"; toolCallId: string; args: Record<string, unknown> }
  | { type: "TOOL_CALL_END"; toolCallId: string }
  | { type: "TEXT_MESSAGE_START"; messageId: string; role: "assistant" }
  | { type: "TEXT_MESSAGE_CONTENT"; messageId: string; delta: string }
  | {
      type: "TEXT_MESSAGE_END";
      messageId: string;
      message: ChatMessage;
    }
  | { type: "ANALYSIS_DATA"; data: Record<string, unknown> };
