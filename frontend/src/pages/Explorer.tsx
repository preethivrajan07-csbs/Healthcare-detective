import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { apiGet, type Disease, type MetricsData } from "../api";

export default function Explorer() {
  const [disease, setDisease] = useState<Disease>("heart");
  const [metrics, setMetrics] = useState<MetricsData | null>(null);

  useEffect(() => {
    apiGet<MetricsData>(`/metrics/${disease}`).then(setMetrics).catch(() => setMetrics(null));
  }, [disease]);

  const balance = metrics
    ? Object.entries(metrics.eda.class_balance).map(([k, v]) => ({
        label: k === "0" || k === "0.0" ? "Negative" : "Positive",
        count: v,
      }))
    : [];

  const stats = metrics?.eda.feature_stats ?? {};
  const statRows = Object.entries(stats).map(([name, s]) => {
    const st = s as { mean: number; min: number; max: number };
    return { name, mean: st.mean, min: st.min, max: st.max };
  });

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl font-bold">Data Explorer</h1>
        <p className="text-slate-500 mt-1">UCI dataset summaries from training EDA.</p>
      </div>

      <select
        value={disease}
        onChange={(e) => setDisease(e.target.value as Disease)}
        className="rounded-xl border px-4 py-2 dark:bg-slate-800"
      >
        <option value="heart">Heart Disease</option>
        <option value="diabetes">Diabetes</option>
      </select>

      {metrics ? (
        <>
          <div className="grid sm:grid-cols-3 gap-4">
            <div className="card text-center">
              <p className="text-3xl font-bold text-clinical-600">{metrics.eda.n_samples}</p>
              <p className="text-sm text-slate-500">Total samples</p>
            </div>
            <div className="card text-center">
              <p className="text-3xl font-bold">{metrics.best_model}</p>
              <p className="text-sm text-slate-500">Best model</p>
            </div>
            <div className="card text-center">
              <p className="text-3xl font-bold">{metrics.test_metrics.roc_auc.toFixed(3)}</p>
              <p className="text-sm text-slate-500">Test AUC</p>
            </div>
          </div>

          <div className="card">
            <h2 className="font-bold mb-4">Class distribution</h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={balance}>
                <XAxis dataKey="label" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#0369a1" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="card overflow-x-auto">
            <h2 className="font-bold mb-4">Feature statistics</h2>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b">
                  <th className="pb-2">Feature</th>
                  <th>Mean</th>
                  <th>Min</th>
                  <th>Max</th>
                </tr>
              </thead>
              <tbody>
                {statRows.map((r) => (
                  <tr key={r.name} className="border-b dark:border-slate-800">
                    <td className="py-2 font-medium">{r.name}</td>
                    <td>{r.mean?.toFixed(2)}</td>
                    <td>{r.min?.toFixed(2)}</td>
                    <td>{r.max?.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : (
        <p className="text-amber-600">Train models to populate explorer.</p>
      )}
    </div>
  );
}
