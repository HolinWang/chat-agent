import { Composer } from "./Composer";
import { MessageList } from "./MessageList";
import { QuickActions } from "./QuickActions";
import { TechniquePanel } from "./TechniquePanel";
import type { UseChatResult } from "../hooks/useChat";

type Props = {
  chat: UseChatResult;
};

export function ChatWindow({ chat }: Props) {
  return (
    <div className="page">
      <header className="hero">
        <div>
          <p className="eyebrow">E-commerce Demo</p>
          <h1>智能客服系统</h1>
          <p className="subtitle">React + FastAPI + Chroma 的最小可运行骨架</p>
        </div>
      </header>

      <main className="shell">
        <aside className="sidebar">
          <QuickActions onQuickSend={chat.sendMessage} />
          <TechniquePanel debug={chat.latestDebug} />
        </aside>

        <section className="chat">
          <MessageList messages={chat.messages} />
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
