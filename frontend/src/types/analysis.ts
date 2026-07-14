export type IntentDistribution = {
  intent: string;
  count: number;
  percentage: number;
};

export type TimelinePoint = {
  date: string;
  count: number;
};

export type TopPolicy = {
  topic: string;
  hits: number;
};

export type AnalysisResult = {
  total_conversations: number;
  total_messages: number;
  intent_distribution: IntentDistribution[];
  timeline: TimelinePoint[];
  top_policies: TopPolicy[];
  avg_response_time: string;
  popular_order_ids: string[];
};

export type ImportPreviewResult = {
  total: number;
  valid: number;
  preview: Record<string, string>[];
};

export type AnalysisState = {
  loading: boolean;
  status: string;
  currentStep?: string;
  data?: AnalysisResult;
  importResult?: ImportPreviewResult;
  progressMessages: string[];
};

export type ExportFormat = "json" | "csv";

export type TabView = "chat" | "analysis" | "import-export";
