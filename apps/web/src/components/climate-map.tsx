import type { Hazard, MapPoint } from "@/lib/types";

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

interface ClimateMapProps {
  points: MapPoint[];
  hazard: Hazard;
}

export function ClimateMap({ points, hazard }: ClimateMapProps) {
  return (
    <div className="map-panel">
      <div className="map-grid">
        {points.map((point, index) => {
          const x = ((point.lon + 180) / 360) * 100;
          const y = ((90 - point.lat) / 180) * 100;
          const size = 9 + point.risk_score * 18;

          return (
            <span
              key={`${point.date}-${point.lat}-${point.lon}-${index}`}
              className="map-point"
              title={`${point.risk_level} risk | ${point.lat.toFixed(1)}, ${point.lon.toFixed(1)} | ${point.risk_score.toFixed(2)}`}
              style={{
                left: `${x}%`,
                top: `${y}%`,
                width: `${size}px`,
                height: `${size}px`,
                backgroundColor: palettes[hazard][point.risk_level],
              }}
            />
          );
        })}
      </div>

      <div className="map-axis axis-top">
        <span>West</span>
        <span>Global risk field</span>
        <span>East</span>
      </div>
      <div className="map-axis axis-side">
        <span>North</span>
        <span>Equator</span>
        <span>South</span>
      </div>
    </div>
  );
}
