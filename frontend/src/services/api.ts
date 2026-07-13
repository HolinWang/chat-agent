import type { ChatResponse } from "../types/chat";

type ChatRequest = {
  message: string;
  session_id: string;
  user_id: string;
};

export async function chatApi(payload: ChatRequest): Promise<ChatResponse> {
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error("Chat API request failed");
  }

  return response.json() as Promise<ChatResponse>;
}
