import { useState, useRef, useCallback } from "react";
import type { AgUiEvent } from "../types/chat";
import type { ImportPreviewResult, ExportFormat } from "../types/analysis";
import {
  exportConversations,
  importConversations,
} from "../services/analysisApi";

type ImportState = {
  loading: boolean;
  status: string;
  progressMessages: string[];
  result?: ImportPreviewResult;
};

export function ExportImportPanel() {
  const [exportFormat, setExportFormat] = useState<ExportFormat>("json");
  const [includeAnalysis, setIncludeAnalysis] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [importState, setImportState] = useState<ImportState>({
    loading: false,
    status: "",
    progressMessages: [],
  });
  const [importError, setImportError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleImportEvent = useCallback((event: AgUiEvent) => {
    switch (event.type) {
      case "RUN_STARTED":
        setImportState((s) => ({ ...s, loading: true, status: "导入已启动", progressMessages: [] }));
        setImportError(null);
        return;
      case "STEP_STARTED":
        setImportState((s) => ({
          ...s,
          currentStep: event.step.name ?? event.step.id,
          progressMessages: [...s.progressMessages, `▶ ${event.step.name ?? event.step.id}`],
        }));
        return;
      case "STEP_FINISHED":
        setImportState((s) => ({ ...s, currentStep: undefined }));
        return;
      case "TEXT_MESSAGE_CONTENT":
        setImportState((s) => ({
          ...s,
          progressMessages: [...s.progressMessages, `  ${event.delta}`],
        }));
        return;
      case "ANALYSIS_DATA": {
        const data = event.data as { import_result?: ImportPreviewResult };
        if (data.import_result) {
          setImportState((s) => ({ ...s, result: data.import_result, status: "导入完成" }));
        }
        return;
      }
      case "RUN_FINISHED":
        setImportState((s) => ({ ...s, loading: false }));
        return;
      case "RUN_ERROR":
        setImportState((s) => ({ ...s, loading: false, status: `错误：${event.message ?? "未知"}` }));
        return;
    }
  }, []);

  async function handleExport() {
    setExporting(true);
    try {
      await exportConversations(exportFormat, includeAnalysis);
    } catch (err) {
      console.error("Export failed:", err);
    } finally {
      setExporting(false);
    }
  }

  async function handleFileImport(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    const format: ExportFormat = file.name.endsWith(".csv") ? "csv" : "json";

    setImportState({ loading: true, status: "读取文件中…", progressMessages: [] });
    setImportError(null);

    try {
      await importConversations(file, format, handleImportEvent);
    } catch (err) {
      setImportError(err instanceof Error ? err.message : "导入失败");
      setImportState((s) => ({ ...s, loading: false }));
    }

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  return (
    <div className="export-import-panel">
      <div className="panel-header">
        <h2>导入导出</h2>
        <p>导出会话数据或导入历史对话</p>
      </div>

      {/* 导出区域 */}
      <section className="export-section">
        <h3>导出数据</h3>
        <div className="export-controls">
          <div className="control-group">
            <label>格式：</label>
            <div className="segmented-control">
              <button
                className={exportFormat === "json" ? "active" : ""}
                onClick={() => setExportFormat("json")}
              >
                JSON
              </button>
              <button
                className={exportFormat === "csv" ? "active" : ""}
                onClick={() => setExportFormat("csv")}
              >
                CSV
              </button>
            </div>
          </div>
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={includeAnalysis}
              onChange={(e) => setIncludeAnalysis(e.target.checked)}
            />
            <span>包含分析数据</span>
          </label>
          <button
            className="btn-primary"
            onClick={handleExport}
            disabled={exporting}
          >
            {exporting ? "导出中…" : `导出 ${exportFormat.toUpperCase()}`}
          </button>
        </div>
      </section>

      {/* 导入区域 */}
      <section className="import-section">
        <h3>导入数据</h3>
        <p className="section-desc">支持 JSON 或 CSV 格式的会话数据导入</p>
        <div className="import-controls">
          <label className="btn-secondary">
            {importState.loading ? "导入中…" : "选择文件"}
            <input
              ref={fileInputRef}
              type="file"
              accept=".json,.csv"
              onChange={handleFileImport}
              hidden
            />
          </label>
        </div>

        {importError ? <div className="analysis-error">{importError}</div> : null}

        {/* 导入流程流式输出 */}
        {importState.progressMessages.length > 0 ? (
          <div className="analysis-stream">
            {importState.progressMessages.map((msg, i) => (
              <div key={i} className="stream-line">{msg}</div>
            ))}
          </div>
        ) : null}

        {/* 导入预览结果 */}
        {importState.result ? (
          <div className="import-preview">
            <h4>导入预览</h4>
            <p>共 {importState.result.total} 条记录，{importState.result.valid} 条有效</p>
            {importState.result.preview.length > 0 ? (
              <table className="preview-table">
                <thead>
                  <tr>
                    {Object.keys(importState.result.preview[0]).map((key) => (
                      <th key={key}>{key}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {importState.result.preview.map((row, i) => (
                    <tr key={i}>
                      {Object.values(row).map((val, j) => (
                        <td key={j}>{val}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : null}
          </div>
        ) : null}
      </section>

      {!exporting && !importState.loading && !importState.result ? (
        <div className="analysis-placeholder">
          <p>选择导出格式后点击导出按钮下载数据，或上传文件导入历史会话。</p>
        </div>
      ) : null}
    </div>
  );
}
