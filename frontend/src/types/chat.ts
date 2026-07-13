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
};
