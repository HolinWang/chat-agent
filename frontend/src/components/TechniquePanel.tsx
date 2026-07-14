import type { ChatDebug } from "../types/chat";

type TechniqueState = "idle" | "active" | "used";

type Props = {
  debug?: ChatDebug;
  loading?: boolean;
  currentStep?: string;
  toolCall?: { id: string; name: string; args?: Record<string, unknown> };
};

const techniqueDefs: { key: string; name: string; label: string; backend: string; alwaysOn: boolean }[] = [
  { key: "prompt", name: "Prompt", label: "设定客服身份和回复边界", backend: "core/prompt.py", alwaysOn: true },
  { key: "context", name: "Context", label: "保留会话状态和最近意图", backend: "core/context.py", alwaysOn: true },
  { key: "harness", name: "Harness", label: "安全检查、缓存、错误兜底", backend: "core/harness.py", alwaysOn: true },
  { key: "rag", name: "RAG", label: "检索退换货政策和 FAQ", backend: "knowledge/rag.py", alwaysOn: false },
  { key: "function_calling", name: "Function Calling", label: "调用订单/物流查询工具", backend: "tools/order.py", alwaysOn: false },
  { key: "agent", name: "Agent", label: "识别意图并选择能力", backend: "agents/customer_service.py", alwaysOn: true },
  { key: "fine_tuning", name: "Fine-tuning", label: "后续可用历史话术微调", backend: "core/fine_tuning.py", alwaysOn: true },
];

function getTechniqueState(key: string, debug?: ChatDebug, loading?: boolean, currentStep?: string, toolCall?: { name: string }): TechniqueState {
  if (!debug && !loading) return "idle";
  if (loading) {
    if (key === "agent" && currentStep?.includes("intent")) return "active";
    if (key === "function_calling" && (currentStep?.includes("tool") || !!toolCall)) return "active";
    if (key === "rag" && currentStep?.includes("search")) return "active";
  }
  const value = debug?.[key];
  if (!value) return "idle";
  if (typeof value === "string" && value.includes("未调用")) return "idle";
  if (typeof value === "string" && value.includes("等待")) return "idle";
  return "used";
}

function techniqueData(key: string, debug?: ChatDebug): string {
  const raw = debug?.[key];
  if (!raw) return "";
  if (Array.isArray(raw)) return raw.join(", ");
  return String(raw);
}

export function TechniquePanel({ debug, loading, currentStep, toolCall }: Props) {
  return (
    <section className="technique-panel">
      <div className="tech-panel-header">
        <h2>七种技术落地监控</h2>
        <span className="tech-panel-subtitle">实时观测 LLM Agent 全链路</span>
      </div>

      <div className="technique-list">
        {techniqueDefs.map((tech) => {
          const state = getTechniqueState(tech.key, debug, loading, currentStep, toolCall);
          const dataText = techniqueData(tech.key, debug);
          const isAlwaysOn = tech.alwaysOn && state !== "idle";

          return (
            <article key={tech.key} className={`technique-item state-${state}`}>
              <div className="technique-row">
                <span className={`tech-dot dot-${state}`} />
                <div className="technique-body">
                  <div className="technique-head">
                    <strong>{tech.name}</strong>
                    <span className="tech-file">{tech.backend}</span>
                  </div>
                  <p className="technique-desc">{tech.label}</p>
                  {dataText ? (
                    <div className={`technique-data${state === "active" ? " streaming-glow" : ""}`}>
                      {dataText}
                    </div>
                  ) : null}
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {/* Legend */}
      <div className="tech-legend">
        <span><span className="tech-dot dot-idle" /> 待命</span>
        <span><span className="tech-dot dot-active" /> 执行中</span>
        <span><span className="tech-dot dot-used" /> 已完成</span>
      </div>
    </section>
  );
}
