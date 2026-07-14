import { useEffect, useRef, useState } from "react";
import type { ChatMessage } from "../types/chat";
import { exportConversations, importConversations } from "../services/analysisApi";

type Props = {
  messages: ChatMessage[];
  onTriggerAnalysis?: () => void;
};

function AnalysisInlineView({ data, phase }: { data: Record<string, unknown>; phase: string }) {
  const intentDist = data.intent_distribution as Array<Record<string, unknown>> | undefined;
  const topPolicies = data.top_policies as Array<Record<string, unknown>> | undefined;
  const hasMetrics = phase === "metrics" || !!data.total_conversations;
  const hasBars = phase === "intent_distribution" || !!intentDist;
  const hasPolicies = phase === "top_policies" || !!topPolicies;

  return (
    <div className={`chat-analysis-inline phase-${phase}`}>
      <div className="analysis-inline-header">分析结果摘要</div>

      {hasMetrics ? (
        <div className="analysis-inline-metrics stage-enter">
          <div className="inline-metric">
            <span className="inline-metric-val">{String(data.total_conversations ?? "-")}</span>
            <span className="inline-metric-label">会话</span>
          </div>
          <div className="inline-metric">
            <span className="inline-metric-val">{String(data.total_messages ?? "-")}</span>
            <span className="inline-metric-label">消息</span>
          </div>
          <div className="inline-metric">
            <span className="inline-metric-val">{String(data.avg_response_time ?? "-")}</span>
            <span className="inline-metric-label">响应</span>
          </div>
          <div className="inline-metric">
            <span className="inline-metric-val">
              {Array.isArray(data.popular_order_ids)
                ? data.popular_order_ids.join(", ")
                : "-"}
            </span>
            <span className="inline-metric-label">热门订单</span>
          </div>
        </div>
      ) : null}

      {hasBars && intentDist && intentDist.length > 0 ? (
        <div className="analysis-inline-bar-list stage-enter">
          {intentDist.map((item, i) => {
            const pct = Number(item.percentage ?? 0);
            return (
              <div key={i} className="analysis-inline-bar-row">
                <span className="inline-bar-label">{String(item.intent ?? "other")}</span>
                <div className="inline-bar-track">
                  <div className="inline-bar-fill" style={{ width: `${pct}%` }} />
                </div>
                <span className="inline-bar-val">{pct}%</span>
              </div>
            );
          })}
        </div>
      ) : null}

      {hasPolicies && topPolicies && topPolicies.length > 0 ? (
        <div className="analysis-inline-policies stage-enter">
          {topPolicies.slice(0, 5).map((p, i) => (
            <span key={i} className="inline-policy-tag">
              {String(p.topic ?? "")} ({String(p.hits ?? "")})
            </span>
          ))}
        </div>
      ) : null}
    </div>
  );
}

type ActionHandler = (type: string) => void;

function ChatActions({ actions, onAction, importing }: { actions: { label: string; type: string; icon?: string }[]; onAction: ActionHandler; importing: boolean }) {
  const fileRef = useRef<HTMLInputElement | null>(null);

  function handleClick(type: string) {
    if (type === "import" && fileRef.current) {
      fileRef.current.click();
      return;
    }
    onAction(type);
  }

  return (
    <div className="chat-actions-bar">
      {actions.map((action) =>
        action.type === "import" ? (
          <label key={action.type} className="chat-action-btn import-btn">
            {importing ? "导入中..." : action.label}
            <input
              ref={fileRef}
              type="file"
              accept=".json,.csv"
              hidden
              onChange={async (e) => {
                const file = e.target.files?.[0];
                if (file && onAction) {
                  const format: "json" | "csv" = file.name.endsWith(".csv") ? "csv" : "json";
                  await importConversations(file, format, () => {});
                  onAction("import_done");
                }
                if (e.target) e.target.value = "";
              }}
            />
          </label>
        ) : (
          <button
            key={action.type}
            className={`chat-action-btn action-${action.type}`}
            onClick={() => handleClick(action.type)}
          >
            {action.label}
          </button>
        )
      )}
    </div>
  );
}

export function MessageList({ messages, onTriggerAnalysis }: Props) {
  const endRef = useRef<HTMLDivElement | null>(null);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages]);

  async function handleAction(type: string) {
    if (type === "analysis" && onTriggerAnalysis) {
      onTriggerAnalysis();
      return;
    }
    if (type === "export_json" || type === "export_csv") {
      setExporting(true);
      try {
        const format = type === "export_json" ? "json" : "csv";
        await exportConversations(format, false);
      } finally {
        setExporting(false);
      }
      return;
    }
  }

  return (
    <div className="messages">
      {messages.map((message, index) => (
        <div key={`${message.role}-${index}`} className={`message ${message.role}`}>
          <div className={`bubble${message.streaming ? " streaming" : ""}`}>
            {message.streaming ? (
              <span className="streaming-text">
                {message.content}
                <span className="typewriter-cursor">|</span>
              </span>
            ) : (
              <p>{message.content}</p>
            )}

            {message.role === "assistant" && message.analysisData ? (
              <AnalysisInlineView
                data={message.analysisData}
                phase={String(message.analysisData.phase ?? "full")}
              />
            ) : null}

            {message.role === "assistant" && message.actions && message.actions.length > 0 && !message.streaming ? (
              <ChatActions actions={message.actions} onAction={handleAction} importing={false} />
            ) : null}

            {message.role === "assistant" && !message.streaming && (message.intent || message.sources?.length) ? (
              <div className="message-meta">
                {message.intent ? <span>{message.intent}</span> : null}
                {message.sources?.map((source) => (
                  <span key={source}>{source}</span>
                ))}
              </div>
            ) : null}
          </div>
        </div>
      ))}
      <div ref={endRef} className="message-end" />
    </div>
  );
}
