import { useState } from "react";
import { sendChatThroughHarness } from "../harness/chatHarness";
import type { ChatMessage, ChatDebug } from "../types/chat";

export type UseChatResult = {
  input: string;
  loading: boolean;
  messages: ChatMessage[];
  latestDebug?: ChatDebug;
  setInput: (value: string) => void;
  sendMessage: (text?: string) => Promise<void>;
};

export function useChat(): UseChatResult {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: "assistant", content: "你好，我是电商智能客服，可以帮你查订单、物流和退换货政策。" },
  ]);
  const [latestDebug, setLatestDebug] = useState<ChatDebug>();
  const [loading, setLoading] = useState(false);

  async function sendMessage(text?: string) {
    const content = (text ?? input).trim();
    if (!content || loading) return;

    setMessages((current) => [...current, { role: "user", content }]);
    setInput("");
    setLoading(true);

    try {
      const data = await sendChatThroughHarness(content);
      setLatestDebug(data.debug);
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: data.answer,
          intent: data.intent,
          sources: data.sources,
          debug: data.debug,
        },
      ]);
    } catch {
      setMessages((current) => [
        ...current,
        { role: "assistant", content: "服务暂时不可用，请稍后再试。" },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return {
    input,
    loading,
    messages,
    latestDebug,
    setInput,
    sendMessage,
  };
}
