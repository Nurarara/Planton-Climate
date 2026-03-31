import type { Hazard } from "@/lib/types";

const palettes: Record<Hazard, Record<"Low" | "Medium" | "High", string>> = {
  drought: {
    Low: "#E5D1AB",
    Medium: "#D8A54A",
    High: "#8C541D",
  },
  flood: {
    Low: "#B8DDED",
    Medium: "#3C98C7",
    High: "#0F4664",
  },
  heatwave: {
    Low: "#F7CCBA",
    Medium: "#E67053",
    High: "#8A2A1A",
  },
};

interface RiskLegendProps {
  hazard: Hazard;
}

export function RiskLegend({ hazard }: RiskLegendProps) {
  return (
    <div className="legend-row">
      {(["Low", "Medium", "High"] as const).map((level) => (
        <div key={level} className="legend-item">
          <span
            className="legend-swatch"
            style={{ backgroundColor: palettes[hazard][level] }}
          />
          <span>{level}</span>
        </div>
      ))}
    </div>
  );
}
