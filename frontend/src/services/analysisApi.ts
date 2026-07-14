import type { AgUiEvent } from "../types/chat";

export async function streamAnalysis(
  onEvent: (event: AgUiEvent) => void,
): Promise<void> {
  const response = await fetch("/api/analysis/stream", {
    method: "GET",
    headers: { "Accept": "text/event-stream" },
  });

  if (!response.ok || !response.body) {
    throw new Error("Analysis stream request failed");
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

export async function exportConversations(
  format: "json" | "csv",
  includeAnalysis: boolean = false,
): Promise<void> {
  const params = new URLSearchParams({ format });
  if (includeAnalysis) params.set("include_analysis", "true");

  const response = await fetch(
    `/api/export/conversations?${params.toString()}`,
    { method: "GET" },
  );

  if (!response.ok) {
    throw new Error("Export request failed");
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `conversations.${format}`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

export async function importConversations(
  file: File,
  format: "json" | "csv",
  onEvent: (event: AgUiEvent) => void,
): Promise<void> {
  const response = await fetch(
    `/api/import/conversations?format=${format}`,
    {
      method: "POST",
      headers: { "Content-Type": "text/plain" },
      body: await file.text(),
    },
  );

  if (!response.ok || !response.body) {
    throw new Error("Import request failed");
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
