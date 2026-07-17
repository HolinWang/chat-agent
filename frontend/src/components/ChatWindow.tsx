import { Composer } from "./Composer";
import { MessageList } from "./MessageList";
import { QuickActions } from "./QuickActions";
import { TechniquePanel } from "./TechniquePanel";
import type { UseChatResult } from "../hooks/useChat";

type Props = {
  chat: UseChatResult;
};

function ActiveTechniqueBadges({
  loading,
  currentStep,
  toolCall,
}: {
  loading: boolean;
  currentStep?: string;
  toolCall?: { name: string };
}) {
  if (!loading) return null;
  const badges: { label: string; cls: string }[] = [];
  if (currentStep?.includes("intent")) badges.push({ label: "Agent", cls: "badge-agent" });
  if (currentStep?.includes("tool") || !!toolCall) badges.push({ label: "Function Calling", cls: "badge-fn" });
  if (currentStep?.includes("search")) badges.push({ label: "RAG", cls: "badge-rag" });
  if (badges.length === 0) return null;
  return (
    <div className="tech-badges">
      {badges.map((b) => (
        <span key={b.label} className={`tech-badge ${b.cls}`}>{b.label}</span>
      ))}
    </div>
  );
}

export function ChatWindow({ chat }: Props) {
  return (
    <div className="page">
      <header className="hero">
        <p className="eyebrow">E-commerce Demo</p>
        <h1>智能客服系统</h1>
        <p className="subtitle">React + FastAPI + Chroma 的最小可运行骨架</p>
      </header>

      <main className="shell">
        <aside className="sidebar">
          <QuickActions onQuickSend={chat.sendMessage} />
          <TechniquePanel
            debug={chat.latestDebug}
            loading={chat.loading}
            currentStep={chat.currentStep}
            toolCall={chat.toolCall}
          />
        </aside>

        <section className="chat">
          <div className="chat-header">
            <div>
              <h2>客服对话</h2>
              <p>订单、物流、发票和售后政策咨询</p>
            </div>
            <span className={chat.loading ? "status active" : "status"} />
          </div>
          <div className="chat-protocol-state">
            {chat.status ? <div className="state-item">{chat.status}</div> : null}
            {chat.currentStep ? (
              <div className="state-item">当前步骤：{chat.currentStep}</div>
            ) : null}
            {chat.toolCall ? (
              <div className="state-item">工具调用：{chat.toolCall.name}</div>
            ) : null}
            <ActiveTechniqueBadges
              loading={chat.loading}
              currentStep={chat.currentStep}
              toolCall={chat.toolCall}
            />
          </div>
          <MessageList
            loading={chat.loading}
            messages={chat.messages}
            onTriggerAnalysis={() => chat.sendMessage("帮我分析一下最近的客服流水数据")}
          />
          {chat.toolCall?.args ? (
            <div className="tool-call-args">
              <h3>工具调用参数</h3>
              <pre>{JSON.stringify(chat.toolCall.args, null, 2)}</pre>
            </div>
          ) : null}
          <Composer
            value={chat.input}
            loading={chat.loading}
            onChange={chat.setInput}
            onSubmit={chat.sendMessage}
          />
        </section>
      </main>
    </div>
  );
}
