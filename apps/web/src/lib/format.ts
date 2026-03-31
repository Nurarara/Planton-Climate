import type { Hazard, RiskLevel } from "@/lib/types";

export function formatPercent(value: number) {
  return `${value.toFixed(1)}%`;
}

export function formatScore(value: number) {
  return value.toFixed(2);
}

export function hazardLabel(hazard: Hazard) {
  return hazard.charAt(0).toUpperCase() + hazard.slice(1);
}

export function riskTone(level: RiskLevel) {
  if (level === "High") return "risk-high";
  if (level === "Medium") return "risk-medium";
  return "risk-low";
}
