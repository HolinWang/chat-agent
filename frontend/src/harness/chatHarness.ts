import { getSessionContext } from "../context/sessionContext";
import { streamAgUiChat } from "../services/api";
import type { AgUiEvent } from "../types/chat";

export async function sendChatThroughHarness(
  message: string,
  onEvent: (event: AgUiEvent) => void,
) {
  const content = message.trim();
  if (!content) {
    throw new Error("消息不能为空");
  }

  const context = getSessionContext();
  return streamAgUiChat(
    {
      message: content,
      session_id: context.sessionId,
      user_id: context.userId,
    },
    onEvent,
  );
}
