const API_BASE = import.meta.env.VITE_API_URL || "/api";

export type Disease = "heart" | "diabetes";

export async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function apiPost<T>(path: string, body: Record<string, number>): Promise<T> {
  const sessionId = sessionStorage.getItem("hd_session") || crypto.randomUUID();
  sessionStorage.setItem("hd_session", sessionId);
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Session-Id": sessionId,
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export interface PredictResult {
  risk_score: number;
  risk_level: string;
  risk_percent: number;
  disclaimer: string;
}

export interface ExplainResult {
  risk_score: number;
  top_drivers: { feature: string; shap_value: number; label?: string }[];
  plain_language: string[];
  disclaimer: string;
}

export interface ModelInfo {
  disease: string;
  best_model?: string;
  test_roc_auc?: number;
  n_samples?: number;
  status?: string;
}

export interface MetricsData {
  disease: string;
  best_model: string;
  model_comparison: Record<string, { roc_auc: number; f1: number; accuracy: number }>;
  test_metrics: {
    roc_auc: number;
    confusion_matrix: number[][];
    roc_curve: { fpr: number[]; tpr: number[] };
  };
  eda: { n_samples: number; class_balance: Record<string, number>; feature_stats: Record<string, unknown> };
  global_importance: { feature: string; importance: number }[];
}
