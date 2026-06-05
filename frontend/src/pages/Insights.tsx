import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  LineChart, Line, CartesianGrid,
} from "recharts";
import { apiGet, type Disease, type MetricsData } from "../api";

export default function Insights() {
  const [disease, setDisease] = useState<Disease>("heart");
  const [metrics, setMetrics] = useState<MetricsData | null>(null);

  useEffect(() => {
    apiGet<MetricsData>(`/metrics/${disease}`).then(setMetrics).catch(() => setMetrics(null));
  }, [disease]);

  const comparison = metrics
    ? Object.entries(metrics.model_comparison).map(([name, m]) => ({
        name: name.replace(/_/g, " "),
        auc: m.roc_auc,
        f1: m.f1,
      }))
    : [];

  const rocData = metrics?.test_metrics.roc_curve.fpr.map((fpr, i) => ({
    fpr,
    tpr: metrics.test_metrics.roc_curve.tpr[i],
  })) ?? [];

  const importance = metrics?.global_importance?.slice(0, 10) ?? [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl font-bold">Model Insights</h1>
        <p className="text-slate-500 mt-1">Leaderboard, ROC curves, and global feature importance.</p>
      </div>

      <select
        value={disease}
        onChange={(e) => setDisease(e.target.value as Disease)}
        className="rounded-xl border px-4 py-2 dark:bg-slate-800 dark:border-slate-700"
      >
        <option value="heart">Heart Disease</option>
        <option value="diabetes">Diabetes</option>
      </select>

      {!metrics ? (
        <p className="text-amber-600">No metrics — run training first.</p>
      ) : (
        <>
          <div className="card">
            <h2 className="font-bold mb-4">Model Leaderboard</h2>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b dark:border-slate-700">
                  <th className="pb-2">Model</th>
                  <th>ROC-AUC</th>
                  <th>F1</th>
                </tr>
              </thead>
              <tbody>
                {comparison
                  .sort((a, b) => b.auc - a.auc)
                  .map((row) => (
                    <tr key={row.name} className="border-b dark:border-slate-800">
                      <td className="py-2 font-medium">
                        {row.name}
                        {row.name === metrics.best_model.replace(/_/g, " ") && (
                          <span className="ml-2 text-xs bg-clinical-100 text-clinical-700 px-2 py-0.5 rounded-full">
                            best
                          </span>
                        )}
                      </td>
                      <td>{row.auc.toFixed(4)}</td>
                      <td>{row.f1.toFixed(4)}</td>
                    </tr>
                  ))}
              </tbody>
            </table>
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <div className="card">
              <h2 className="font-bold mb-4">ROC Curve (test)</h2>
              <ResponsiveContainer width="100%" height={260}>
                <LineChart data={rocData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="fpr" name="FPR" />
                  <YAxis name="TPR" />
                  <Tooltip />
                  <Line type="monotone" dataKey="tpr" stroke="#0d9488" dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
            <div className="card">
              <h2 className="font-bold mb-4">Feature Importance</h2>
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={importance} layout="vertical">
                  <XAxis type="number" />
                  <YAxis type="category" dataKey="feature" width={90} tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="importance" fill="#0d9488" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
