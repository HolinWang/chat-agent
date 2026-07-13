import { getSessionContext } from "../context/sessionContext";
import { chatApi } from "../services/api";

export async function sendChatThroughHarness(message: string) {
  const content = message.trim();
  if (!content) {
    throw new Error("消息不能为空");
  }

  const context = getSessionContext();
  return chatApi({
    message: content,
    session_id: context.sessionId,
    user_id: context.userId,
  });
}
