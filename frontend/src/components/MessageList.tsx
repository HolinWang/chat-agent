import { useEffect, useRef, useState } from "react";
import type { ChatMessage } from "../types/chat";
import { exportConversations, importConversations } from "../services/analysisApi";

type Props = {
  messages: ChatMessage[];
  loading: boolean;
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
              {Array.isArray(data.popular_order_ids) ? data.popular_order_ids.join(", ") : "-"}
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
    if (type === "import" && fileRef.current) { fileRef.current.click(); return; }
    onAction(type);
  }
  return (
    <div className="chat-actions-bar">
      {actions.map((action) =>
        action.type === "import" ? (
          <label key={action.type} className="chat-action-btn import-btn">
            {importing ? "导入中..." : action.label}
            <input ref={fileRef} type="file" accept=".json,.csv" hidden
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
          <button key={action.type} className={`chat-action-btn action-${action.type}`} onClick={() => handleClick(action.type)}>
            {action.label}
          </button>
        )
      )}
    </div>
  );
}

function LoadingIndicator() {
  const [dots, setDots] = useState(".");
  useEffect(() => {
    const timer = setInterval(() => { setDots((prev) => (prev.length >= 3 ? "." : prev + ".")); }, 400);
    return () => clearInterval(timer);
  }, []);

  const styles = {
    wrapper: { display: "flex", alignItems: "flex-start", padding: "8px 0", marginBottom: 4 },
    bubble: {
      display: "flex", alignItems: "center", gap: 10, padding: "12px 18px",
      borderRadius: 12, background: "#fff", boxShadow: "0 1px 3px rgba(0,0,0,0.06)",
      maxWidth: "70%",
    },
    robotWrap: {
      width: 36, height: 36, borderRadius: "50%", background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
      display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0,
    },
    dots: { color: "#666", fontSize: 14, fontWeight: 500 },
  };

  return (
    <div style={styles.wrapper}>
      <div style={styles.bubble}>
        <div style={styles.robotWrap}>
          <svg width="22" height="22" viewBox="0 0 32 32" fill="none">
            <rect x="4" y="8" width="24" height="18" rx="4" fill="#fff" opacity="0.9"/>
            <circle cx="11" cy="17" r="2" fill="#667eea"/>
            <circle cx="21" cy="17" r="2" fill="#667eea"/>
            <path d="M10 23 Q16 28 22 23" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" fill="none" opacity="0.8"/>
            <rect x="12" y="4" width="8" height="4" rx="2" fill="#fff" opacity="0.6"/>
            <line x1="16" y1="1" x2="16" y2="4" stroke="#fff" strokeWidth="1.5" strokeLinecap="round" opacity="0.5"/>
          </svg>
        </div>
        <span style={styles.dots}>正在思考{dots}</span>
      </div>
    </div>
  );
}

export function MessageList({ messages, loading, onTriggerAnalysis }: Props) {
  const endRef = useRef<HTMLDivElement | null>(null);
  const [exporting, setExporting] = useState(false);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [messages, loading]);

  async function handleAction(type: string) {
    if (type === "analysis" && onTriggerAnalysis) { onTriggerAnalysis(); return; }
    if (type === "export_json" || type === "export_csv") {
      setExporting(true);
      try { const format = type === "export_json" ? "json" : "csv"; await exportConversations(format, false); }
      finally { setExporting(false); }
      return;
    }
  }

  return (
    <div className="messages">
      {messages.map((message, index) => (
        <div key={`${message.role}-${index}`} className={`message ${message.role}`}>
          <div className={`bubble${message.streaming ? " streaming" : ""}`}>
            {message.streaming ? (
              <span className="streaming-text">{message.content}<span className="typewriter-cursor">|</span></span>
            ) : (
              <p>{message.content}</p>
            )}
            {message.role === "assistant" && message.analysisData ? (
              <AnalysisInlineView data={message.analysisData} phase={String(message.analysisData.phase ?? "full")} />
            ) : null}
            {message.role === "assistant" && message.actions && message.actions.length > 0 && !message.streaming ? (
              <ChatActions actions={message.actions} onAction={handleAction} importing={false} />
            ) : null}
            {message.role === "assistant" && !message.streaming && (message.intent || message.sources?.length) ? (
              <div className="message-meta">
                {message.intent ? <span>{message.intent}</span> : null}
                {message.sources?.map((source) => <span key={source}>{source}</span>)}
              </div>
            ) : null}
          </div>
        </div>
      ))}
      {loading && <LoadingIndicator />}
      <div ref={endRef} className="message-end" />
    </div>
  );
}
