import { useState, useCallback } from "react";
import type { AgUiEvent } from "../types/chat";
import type {
  AnalysisResult,
  AnalysisState,
} from "../types/analysis";
import { streamAnalysis } from "../services/analysisApi";

const INITIAL_STATE: AnalysisState = {
  loading: false,
  status: "",
  progressMessages: [],
};

export function AnalysisDashboard() {
  const [state, setState] = useState<AnalysisState>(INITIAL_STATE);
  const [error, setError] = useState<string | null>(null);

  const handleEvent = useCallback((event: AgUiEvent) => {
    switch (event.type) {
      case "RUN_STARTED":
        setState((s) => ({ ...s, loading: true, status: "分析已启动", progressMessages: [] }));
        return;
      case "STATE_SNAPSHOT": {
        const snap = event.snapshot as Record<string, string>;
        setState((s) => ({ ...s, status: snap.phase ?? snap.status ?? "处理中" }));
        return;
      }
      case "STEP_STARTED":
        setState((s) => ({
          ...s,
          currentStep: event.step.name ?? event.step.id,
          progressMessages: [
            ...s.progressMessages,
            `▶ ${event.step.name ?? event.step.id}`,
          ],
        }));
        return;
      case "STEP_FINISHED":
        setState((s) => ({ ...s, currentStep: undefined }));
        return;
      case "TEXT_MESSAGE_CONTENT":
        setState((s) => ({
          ...s,
          progressMessages: [
            ...s.progressMessages,
            `  ${event.delta}`,
          ],
        }));
        return;
      case "ANALYSIS_DATA": {
        const data = event.data as unknown as AnalysisResult;
        setState((s) => ({ ...s, data, status: "分析完成" }));
        return;
      }
      case "RUN_FINISHED":
        setState((s) => ({ ...s, loading: false, status: "分析完成" }));
        return;
      case "RUN_ERROR":
        setState((s) => ({ ...s, loading: false, status: `错误：${event.message ?? "未知"}` }));
        return;
    }
  }, []);

  async function runAnalysis() {
    setError(null);
    setState(INITIAL_STATE);
    try {
      await streamAnalysis(handleEvent);
    } catch (err) {
      setError(err instanceof Error ? err.message : "分析请求失败");
      setState((s) => ({ ...s, loading: false }));
    }
  }

  return (
    <div className="analysis-dashboard">
      <div className="analysis-header">
        <h2>流水数据分析</h2>
        <p>客服会话指标、意图分布与趋势洞察</p>
      </div>

      <div className="analysis-toolbar">
        <button
          className="btn-primary"
          onClick={runAnalysis}
          disabled={state.loading}
        >
          {state.loading ? "分析中…" : "运行分析"}
        </button>
        {state.loading && state.currentStep ? (
          <span className="analysis-step-indicator">当前：{state.currentStep}</span>
        ) : null}
      </div>

      {error ? <div className="analysis-error">{error}</div> : null}

      {/* 流程状态流式输出 */}
      {state.progressMessages.length > 0 ? (
        <div className="analysis-stream">
          {state.progressMessages.map((msg, i) => (
            <div key={i} className="stream-line">
              {msg}
            </div>
          ))}
        </div>
      ) : null}

      {/* 分析结果 */}
      {state.data ? (
        <div className="analysis-results">
          <div className="metrics-grid">
            <div className="metric-card">
              <span className="metric-value">{state.data.total_conversations}</span>
              <span className="metric-label">总会话数</span>
            </div>
            <div className="metric-card">
              <span className="metric-value">{state.data.total_messages}</span>
              <span className="metric-label">总消息数</span>
            </div>
            <div className="metric-card">
              <span className="metric-value">{state.data.avg_response_time}</span>
              <span className="metric-label">平均响应时间</span>
            </div>
            <div className="metric-card">
              <span className="metric-value">{state.data.popular_order_ids.join(", ")}</span>
              <span className="metric-label">热门订单</span>
            </div>
          </div>

          {/* 意图分布 */}
          <section className="analysis-section">
            <h3>意图分布</h3>
            <div className="bar-chart">
              {state.data.intent_distribution.map((item) => (
                <div key={item.intent} className="bar-row">
                  <span className="bar-label">{item.intent}</span>
                  <div className="bar-track">
                    <div
                      className="bar-fill"
                      style={{ width: `${item.percentage}%` }}
                    />
                  </div>
                  <span className="bar-value">
                    {item.count} ({item.percentage}%)
                  </span>
                </div>
              ))}
            </div>
          </section>

          {/* 时间线趋势 */}
          <section className="analysis-section">
            <h3>消息趋势（近7天）</h3>
            <div className="timeline-chart">
              {state.data.timeline.map((point) => {
                const maxCount = Math.max(...state.data!.timeline.map((p) => p.count));
                const heightPct = maxCount > 0 ? (point.count / maxCount) * 100 : 0;
                return (
                  <div key={point.date} className="timeline-bar-wrapper">
                    <div className="timeline-bar-container">
                      <div
                        className="timeline-bar"
                        style={{ height: `${heightPct}%` }}
                      />
                    </div>
                    <span className="timeline-count">{point.count}</span>
                    <span className="timeline-date">{point.date.slice(5)}</span>
                  </div>
                );
              })}
            </div>
          </section>

          {/* 热门政策话题 */}
          <section className="analysis-section">
            <h3>热门政策话题</h3>
            <div className="policy-list">
              {state.data.top_policies.map((policy) => (
                <div key={policy.topic} className="policy-item">
                  <span className="policy-topic">{policy.topic}</span>
                  <span className="policy-hits">{policy.hits} 次提及</span>
                </div>
              ))}
            </div>
          </section>
        </div>
      ) : null}

      {!state.loading && !state.data && !error ? (
        <div className="analysis-placeholder">
          <p>点击"运行分析"按钮，系统将使用 SSE 流式传输分析结果。</p>
          <p>本演示应用会基于会话存储生成模拟分析数据。</p>
        </div>
      ) : null}
    </div>
  );
}
