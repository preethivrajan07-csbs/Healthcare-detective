import type { Disease } from "../api";
import { FEATURE_LABELS } from "../data/defaults";

interface Props {
  disease: Disease;
  values: Record<string, number>;
  onChange: (key: string, value: number) => void;
}

export default function FeatureForm({ disease, values, onChange }: Props) {
  const labels = FEATURE_LABELS[disease];
  return (
    <div className="grid sm:grid-cols-2 gap-4">
      {Object.entries(labels).map(([key, label]) => (
        <label key={key} className="block">
          <span className="text-sm font-medium text-slate-700 dark:text-slate-300">{label}</span>
          <input
            type="number"
            step="any"
            value={values[key] ?? 0}
            onChange={(e) => onChange(key, parseFloat(e.target.value) || 0)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-4 py-2 dark:border-slate-700 dark:bg-slate-800"
          />
        </label>
      ))}
    </div>
  );
}
