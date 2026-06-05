import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Heart, Droplets } from "lucide-react";
import { apiGet, type ModelInfo } from "../api";

export default function Home() {
  const [models, setModels] = useState<ModelInfo[]>([]);

  useEffect(() => {
    apiGet<ModelInfo[]>("/models").then(setModels).catch(() => setModels([]));
  }, []);

  return (
    <div className="space-y-10">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-clinical-600 via-teal-600 to-sky-700 p-10 text-white">
        <div className="relative z-10 max-w-2xl">
          <p className="text-clinical-100 text-sm font-semibold uppercase tracking-widest mb-2">
            Healthcare Predictive Analytics
          </p>
          <h1 className="font-display text-4xl md:text-5xl font-bold leading-tight">
            Detect disease risk before it becomes a crisis
          </h1>
          <p className="mt-4 text-lg text-teal-50/90">
            Dual-disease classification on UCI datasets with normalized records,
            SHAP explainability, and privacy-first local processing.
          </p>
          <Link to="/assess" className="inline-flex items-center gap-2 mt-8 bg-white text-clinical-700 font-semibold px-6 py-3 rounded-xl hover:bg-teal-50 transition">
            Start Risk Assessment <ArrowRight size={18} />
          </Link>
        </div>
        <div className="absolute -right-10 -bottom-10 w-64 h-64 rounded-full bg-white/10 blur-2xl" />
      </section>

      <div className="grid md:grid-cols-2 gap-6">
        {[
          { icon: Heart, title: "Heart Disease", key: "heart", desc: "Cleveland UCI dataset — 13 clinical features" },
          { icon: Droplets, title: "Diabetes", key: "diabetes", desc: "Pima Indians UCI dataset — 8 clinical features" },
        ].map(({ icon: Icon, title, key, desc }) => {
          const m = models.find((x) => x.disease === key);
          return (
            <div key={key} className="card">
              <Icon className="text-clinical-600 mb-3" size={32} />
              <h3 className="font-display text-xl font-bold">{title}</h3>
              <p className="text-slate-500 text-sm mt-1">{desc}</p>
              {m?.test_roc_auc ? (
                <div className="mt-4 flex gap-4">
                  <div>
                    <p className="text-2xl font-bold text-clinical-600">{m.test_roc_auc.toFixed(3)}</p>
                    <p className="text-xs text-slate-500">Test ROC-AUC</p>
                  </div>
                  <div>
                    <p className="text-2xl font-bold">{m.n_samples}</p>
                    <p className="text-xs text-slate-500">Samples</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">{m.best_model}</p>
                    <p className="text-xs text-slate-500">Best model</p>
                  </div>
                </div>
              ) : (
                <p className="mt-4 text-amber-600 text-sm">Train models to see metrics</p>
              )}
            </div>
          );
        })}
      </div>

      <div className="card bg-amber-50 border-amber-200 dark:bg-amber-950/30 dark:border-amber-900">
        <p className="text-sm text-amber-900 dark:text-amber-200">
          <strong>Disclaimer:</strong> This tool is for research and education only. It is not medical advice.
          Always consult a qualified healthcare professional.
        </p>
      </div>
    </div>
  );
}
