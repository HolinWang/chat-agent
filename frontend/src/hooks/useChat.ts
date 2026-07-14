import { useState } from "react";
import { sendChatThroughHarness } from "../harness/chatHarness";
import type { AgUiEvent, ChatMessage, ChatDebug } from "../types/chat";

export type UseChatResult = {
  input: string;
  loading: boolean;
  messages: ChatMessage[];
  latestDebug?: ChatDebug;
  status?: string;
  currentStep?: string;
  toolCall?: {
    id: string;
    name: string;
    args?: Record<string, unknown>;
  };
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
  const [status, setStatus] = useState<string | undefined>("在线");
  const [currentStep, setCurrentStep] = useState<string | undefined>();
  const [toolCall, setToolCall] = useState<{
    id: string;
    name: string;
    args?: Record<string, unknown>;
  }>();

  function updateLastAssistantMessage(updater: (message: ChatMessage) => ChatMessage) {
    setMessages((current) => {
      const next = [...current];
      const lastIndex = [...next]
        .map((message, index) => ({ message, index }))
        .filter(({ message }) => message.role === "assistant" && message.streaming)
        .map(({ index }) => index)
        .pop();

      if (lastIndex === undefined) {
        return current;
      }

      next[lastIndex] = updater(next[lastIndex]);
      return next;
    });
  }

  function handleAgUiEvent(event: AgUiEvent) {
    switch (event.type) {
      case "RUN_STARTED":
        setStatus("会话已启动");
        return;
      case "STATE_SNAPSHOT":
        setStatus(
          event.snapshot.status
            ? `状态：${String(event.snapshot.status)}`
            : "状态更新"
        );
        return;
      case "STEP_STARTED":
        setCurrentStep(event.step.name ?? event.step.id);
        return;
      case "STEP_FINISHED":
        if (event.step.id === "response") {
          setCurrentStep(undefined);
        }
        return;
      case "TOOL_CALL_START":
        setToolCall({ id: event.toolCallId, name: event.toolCallName });
        return;
      case "TOOL_CALL_ARGS":
        setToolCall((current) =>
          current ? { ...current, args: event.args } : current
        );
        return;
      case "TOOL_CALL_END":
        return;
      case "TEXT_MESSAGE_START":
        setMessages((current) => [
          ...current,
          { role: "assistant", content: "", streaming: true },
        ]);
        return;
      case "TEXT_MESSAGE_CONTENT":
        updateLastAssistantMessage((message) => ({
          ...message,
          content: `${message.content ?? ""}${event.delta}`,
        }));
        return;
      case "ANALYSIS_DATA":
        updateLastAssistantMessage((message) => {
          const aEvent = event as Extract<AgUiEvent, { type: "ANALYSIS_DATA" }>;
          const existing = (message.analysisData ?? {}) as Record<string, unknown>;
          return {
            ...message,
            analysisData: { ...existing, ...aEvent.data },
            streaming: true,
          };
        });
        return;
      case "TEXT_MESSAGE_END":
        updateLastAssistantMessage((message) => ({
          ...message,
          content: event.message.content,
          intent: event.message.intent,
          sources: event.message.sources,
          debug: event.message.debug,
          analysisData: (event.message as Record<string, unknown>).analysisData as Record<string, unknown>,
          actions: (event.message as Record<string, unknown>).actions as ChatMessage["actions"],
          streaming: false,
        }));
        setLatestDebug(event.message.debug);
        return;
      case "RUN_FINISHED":
        setStatus("会话已完成");
        return;
      case "RUN_ERROR":
        setStatus(`错误：${event.message ?? "运行失败"}`);
        setMessages((current) => [
          ...current,
          {
            role: "assistant",
            content: event.message ?? "服务异常，请重试。",
            streaming: false,
          },
        ]);
        return;
      default:
        return;
    }
  }

  async function sendMessage(text?: string) {
    const content = (text ?? input).trim();
    if (!content || loading) return;

    setMessages((current) => [...current, { role: "user", content }]);
    setInput("");
    setLoading(true);
    setStatus("等待响应");
    setCurrentStep(undefined);
    setToolCall(undefined);

    try {
      await sendChatThroughHarness(content, handleAgUiEvent);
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
    status,
    currentStep,
    toolCall,
    setInput,
    sendMessage,
  };
}
