interface Props {
  percent: number;
  level: string;
}

export default function RiskGauge({ percent, level }: Props) {
  const colors: Record<string, string> = {
    low: "#22c55e",
    moderate: "#f59e0b",
    high: "#ef4444",
  };
  const color = colors[level] || "#64748b";
  const rotation = (percent / 100) * 180 - 90;

  return (
    <div className="flex flex-col items-center">
      <svg viewBox="0 0 200 120" className="w-64 h-40">
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="14"
          className="dark:stroke-slate-700"
        />
        <path
          d="M 20 100 A 80 80 0 0 1 180 100"
          fill="none"
          stroke={color}
          strokeWidth="14"
          strokeDasharray={`${(percent / 100) * 251} 251`}
          strokeLinecap="round"
        />
        <line
          x1="100"
          y1="100"
          x2={100 + 60 * Math.cos((rotation * Math.PI) / 180)}
          y2={100 + 60 * Math.sin((rotation * Math.PI) / 180)}
          stroke={color}
          strokeWidth="3"
          strokeLinecap="round"
        />
        <circle cx="100" cy="100" r="6" fill={color} />
      </svg>
      <p className="text-4xl font-display font-bold" style={{ color }}>
        {percent}%
      </p>
      <p className="text-lg font-semibold uppercase tracking-wide mt-1" style={{ color }}>
        {level} risk
      </p>
    </div>
  );
}
