import { useCallback, useEffect, useState } from "react";
import { apiPost, type Disease, type PredictResult } from "../api";
import RiskGauge from "../components/RiskGauge";
import { FEATURE_LABELS, getDefaults } from "../data/defaults";

const SLIDER_KEYS: Record<Disease, string[]> = {
  heart: ["age", "chol", "trestbps", "thalach", "oldpeak"],
  diabetes: ["glucose", "bmi", "blood_pressure", "age", "insulin"],
};

const RANGES: Record<string, [number, number]> = {
  age: [20, 90], chol: [100, 400], trestbps: [90, 200], thalach: [70, 200],
  oldpeak: [0, 6], glucose: [50, 200], bmi: [15, 50], blood_pressure: [40, 120],
  insulin: [0, 400],
};

export default function WhatIf() {
  const [disease, setDisease] = useState<Disease>("heart");
  const [values, setValues] = useState(() => getDefaults("heart"));
  const [result, setResult] = useState<PredictResult | null>(null);

  const predict = useCallback(async (v: Record<string, number>) => {
    try {
      const r = await apiPost<PredictResult>(`/predict/${disease}`, v);
      setResult(r);
    } catch {
      setResult(null);
    }
  }, [disease]);

  useEffect(() => {
    const t = setTimeout(() => predict(values), 400);
    return () => clearTimeout(t);
  }, [values, predict]);

  useEffect(() => {
    setValues(getDefaults(disease));
  }, [disease]);

  const labels = FEATURE_LABELS[disease];
  const keys = SLIDER_KEYS[disease];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-display text-3xl font-bold">What-If Simulator</h1>
        <p className="text-slate-500 mt-1">Adjust key features and watch risk update in real time.</p>
      </div>

      <div className="flex gap-2">
        {(["heart", "diabetes"] as Disease[]).map((d) => (
          <button
            key={d}
            type="button"
            onClick={() => setDisease(d)}
            className={`px-5 py-2 rounded-xl font-medium capitalize ${
              disease === d ? "bg-clinical-600 text-white" : "btn-secondary"
            }`}
          >
            {d}
          </button>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card space-y-6">
          {keys.map((key) => {
            const [min, max] = RANGES[key] || [0, 100];
            return (
              <div key={key}>
                <div className="flex justify-between text-sm mb-1">
                  <span>{labels[key]}</span>
                  <span className="font-mono">{values[key]}</span>
                </div>
                <input
                  type="range"
                  min={min}
                  max={max}
                  step={key === "oldpeak" ? 0.1 : 1}
                  value={values[key]}
                  onChange={(e) =>
                    setValues((v) => ({ ...v, [key]: parseFloat(e.target.value) }))
                  }
                  className="w-full accent-clinical-600"
                />
              </div>
            );
          })}
        </div>
        <div className="card flex flex-col items-center justify-center min-h-[280px]">
          {result ? (
            <RiskGauge percent={result.risk_percent} level={result.risk_level} />
          ) : (
            <p className="text-slate-500">Train models and ensure API is running.</p>
          )}
        </div>
      </div>
    </div>
  );
}
