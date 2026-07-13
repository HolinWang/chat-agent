import type { ChatMessage } from "../types/chat";

type Props = {
  messages: ChatMessage[];
};

export function MessageList({ messages }: Props) {
  return (
    <div className="messages">
      {messages.map((message, index) => (
        <div key={`${message.role}-${index}`} className={`message ${message.role}`}>
          <div className="bubble">
            <p>{message.content}</p>
            {message.intent ? <span>意图：{message.intent}</span> : null}
            {message.sources && message.sources.length > 0 ? (
              <span>来源：{message.sources.join(" / ")}</span>
            ) : null}
            {message.debug?.harness ? <span>Harness：{message.debug.harness}</span> : null}
          </div>
        </div>
      ))}
    </div>
  );
}
