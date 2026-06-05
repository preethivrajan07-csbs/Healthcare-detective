import { useState } from "react";
import { apiPost, type Disease, type ExplainResult, type PredictResult } from "../api";
import FeatureForm from "../components/FeatureForm";
import RiskGauge from "../components/RiskGauge";
import { getDefaults } from "../data/defaults";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from "recharts";

export default function Assess() {
  const [disease, setDisease] = useState<Disease>("heart");
  const [values, setValues] = useState(() => getDefaults("heart"));
  const [result, setResult] = useState<PredictResult | null>(null);
  const [explain, setExplain] = useState<ExplainResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const switchDisease = (d: Disease) => {
    setDisease(d);
    setValues(getDefaults(d));
    setResult(null);
    setExplain(null);
  };

  const run = async () => {
    setLoading(true);
    setError("");
    try {
      const [pred, exp] = await Promise.all([
        apiPost<PredictResult>(`/predict/${disease}`, values),
        apiPost<ExplainResult>(`/explain/${disease}`, values),
      ]);
      setResult(pred);
      setExplain(exp);
      const history = JSON.parse(sessionStorage.getItem("hd_history") || "[]");
      history.unshift({
        disease,
        percent: pred.risk_percent,
        level: pred.risk_level,
        at: new Date().toISOString(),
      });
      sessionStorage.setItem("hd_history", JSON.stringify(history.slice(0, 20)));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  const chartData = explain?.top_drivers.map((d) => ({
    name: d.feature.replace(/_/g, " ").slice(0, 20),
    value: d.shap_value,
  })) ?? [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl font-bold">Risk Assessment</h1>
        <p className="text-slate-500 mt-1">Enter clinical features — no personal identifiers collected.</p>
      </div>

      <div className="flex gap-2">
        {(["heart", "diabetes"] as Disease[]).map((d) => (
          <button
            key={d}
            type="button"
            onClick={() => switchDisease(d)}
            className={`px-5 py-2 rounded-xl font-medium capitalize ${
              disease === d ? "bg-clinical-600 text-white" : "btn-secondary"
            }`}
          >
            {d}
          </button>
        ))}
      </div>

      <div className="card">
        <FeatureForm
          disease={disease}
          values={values}
          onChange={(k, v) => setValues((prev) => ({ ...prev, [k]: v }))}
        />
        <button type="button" onClick={run} disabled={loading} className="btn-primary mt-6">
          {loading ? "Analyzing…" : "Calculate Risk"}
        </button>
        {error && <p className="text-red-600 mt-4 text-sm">{error}</p>}
      </div>

      {result && (
        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card flex flex-col items-center">
            <h2 className="font-display text-xl font-bold mb-4">Your Risk Score</h2>
            <RiskGauge percent={result.risk_percent} level={result.risk_level} />
            <div className="flex gap-3 mt-6">
              <button type="button" className="btn-secondary text-sm" onClick={() => window.print()}>
                Print summary
              </button>
              <button
                type="button"
                className="btn-secondary text-sm"
                onClick={() => {
                  const html = `<!DOCTYPE html><html><head><title>Risk Summary</title></head><body>
                    <h1>Healthcare Detective — Risk Summary</h1>
                    <p><strong>Disease:</strong> ${disease}</p>
                    <p><strong>Risk:</strong> ${result.risk_level} (${result.risk_percent}%)</p>
                    <p><em>Not medical advice. Consult a healthcare professional.</em></p>
                  </body></html>`;
                  const blob = new Blob([html], { type: "text/html" });
                  const a = document.createElement("a");
                  a.href = URL.createObjectURL(blob);
                  a.download = `risk-summary-${disease}.html`;
                  a.click();
                }}
              >
                Export HTML
              </button>
            </div>
          </div>
          <div className="card">
            <h2 className="font-display text-xl font-bold mb-4">Why this prediction?</h2>
            <ul className="space-y-2 mb-6">
              {explain?.plain_language.map((line) => (
                <li key={line} className="text-sm bg-slate-50 dark:bg-slate-800 rounded-lg px-4 py-2">
                  {line}
                </li>
              ))}
            </ul>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={chartData} layout="vertical">
                <XAxis type="number" />
                <YAxis type="category" dataKey="name" width={100} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="value">
                  {chartData.map((_, i) => (
                    <Cell key={i} fill={chartData[i].value > 0 ? "#ef4444" : "#22c55e"} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
