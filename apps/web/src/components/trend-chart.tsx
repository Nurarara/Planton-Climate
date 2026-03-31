import type { TrendPoint } from "@/lib/types";

interface TrendChartProps {
  points: TrendPoint[];
}

export function TrendChart({ points }: TrendChartProps) {
  if (points.length === 0) {
    return <div className="empty-state">No trend data available.</div>;
  }

  const width = 640;
  const height = 220;
  const padding = 22;
  const maxValue = Math.max(...points.map((point) => point.mean_risk), 0.01);

  const path = points
    .map((point, index) => {
      const x =
        padding + (index / Math.max(points.length - 1, 1)) * (width - padding * 2);
      const y = height - padding - (point.mean_risk / maxValue) * (height - padding * 2);
      return `${index === 0 ? "M" : "L"} ${x} ${y}`;
    })
    .join(" ");

  return (
    <div className="trend-shell">
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="trend-svg"
        role="img"
        aria-label="Risk trend chart"
      >
        <defs>
          <linearGradient id="trendStroke" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="#A7D8E8" />
            <stop offset="50%" stopColor="#E0C48A" />
            <stop offset="100%" stopColor="#D76C4B" />
          </linearGradient>
        </defs>
        <path
          d={path}
          fill="none"
          stroke="url(#trendStroke)"
          strokeWidth="4"
          strokeLinecap="round"
        />
        {points.map((point, index) => {
          const x =
            padding + (index / Math.max(points.length - 1, 1)) * (width - padding * 2);
          const y =
            height - padding - (point.mean_risk / maxValue) * (height - padding * 2);
          return (
            <circle
              key={point.date}
              cx={x}
              cy={y}
              r="5.5"
              fill="#F4EFE4"
              stroke="#132F3E"
              strokeWidth="2"
            />
          );
        })}
      </svg>
      <div className="trend-labels">
        {points.map((point) => (
          <span key={point.date}>{point.date.slice(5)}</span>
        ))}
      </div>
    </div>
  );
}
