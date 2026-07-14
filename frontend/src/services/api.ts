import type { AgUiEvent, ChatResponse } from "../types/chat";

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

export async function streamAgUiChat(
  payload: ChatRequest,
  onEvent: (event: AgUiEvent) => void,
): Promise<void> {
  const response = await fetch("/api/ag-ui", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!response.ok || !response.body) {
    throw new Error("AG-UI stream request failed");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";

    for (const rawEvent of events) {
      const dataLine = rawEvent
        .split("\n")
        .find((line) => line.startsWith("data:"));

      if (!dataLine) continue;
      onEvent(JSON.parse(dataLine.slice(5).trim()) as AgUiEvent);
    }
  }
}
