import { useEffect, useState } from "react";
import { apiGet } from "../api";

interface EthicsData {
  title: string;
  principles: { name: string; detail: string }[];
  disclaimer: string;
}

export default function Ethics() {
  const [data, setData] = useState<EthicsData | null>(null);

  useEffect(() => {
    apiGet<EthicsData>("/ethics").then(setData).catch(() => null);
  }, []);

  if (!data) return <p>Loading ethics content…</p>;

  return (
    <div className="space-y-8">
      <h1 className="font-display text-3xl font-bold">{data.title}</h1>
      <div className="space-y-4">
        {data.principles.map((p) => (
          <div key={p.name} className="card">
            <h2 className="font-bold text-clinical-700 dark:text-clinical-500">{p.name}</h2>
            <p className="mt-2 text-slate-600 dark:text-slate-400">{p.detail}</p>
          </div>
        ))}
      </div>
      <div className="rounded-2xl border-2 border-amber-300 bg-amber-50 p-6 dark:bg-amber-950/30 dark:border-amber-800">
        <p className="font-semibold text-amber-900 dark:text-amber-200">{data.disclaimer}</p>
      </div>
    </div>
  );
}
