export type Hazard = "drought" | "flood" | "heatwave";
export type RiskLevel = "Low" | "Medium" | "High";
export type SourceMode = "cloud" | "fallback";

export interface HazardMetadata {
  id: Hazard;
  label: string;
  accent: string;
  description: string;
  score_explainer: string;
}

export interface MetadataResponse {
  project_name: string;
  tagline: string;
  description: string;
  refresh: {
    cadence: string;
    last_updated: string;
    source_mode: SourceMode;
  };
  hazards: HazardMetadata[];
  sources: string[];
  limits: string[];
  how_to_use: string[];
}

export interface InsightCard {
  title: string;
  value: string;
  detail: string;
  tone: string;
}

export interface TrendPoint {
  date: string;
  mean_risk: number;
  high_risk_share: number;
}

export interface RankingItem {
  name: string;
  slug: string | null;
  country: string | null;
  risk_score: number;
  risk_level: RiskLevel | null;
  description: string;
}

export interface SignalItem {
  title: string;
  metric: string;
  detail: string;
  href: string;
}

export interface OverviewResponse {
  hazard: Hazard;
  source_mode: SourceMode;
  last_updated: string;
  insight_cards: InsightCard[];
  trend: TrendPoint[];
  top_countries: RankingItem[];
  top_locations: RankingItem[];
  latest_signals: SignalItem[];
}

export interface MapPoint {
  date: string;
  lat: number;
  lon: number;
  risk_score: number;
  risk_level: RiskLevel;
}

export interface MapResponse {
  hazard: Hazard;
  source_mode: SourceMode;
  last_updated: string;
  selected_date: string;
  points: MapPoint[];
}

export interface RankingsResponse {
  hazard: Hazard;
  scope: "city" | "country";
  source_mode: SourceMode;
  last_updated: string;
  items: RankingItem[];
}

export interface SearchResult {
  name: string;
  slug: string;
  country: string;
  kind: string;
}

export interface SearchResponse {
  query: string;
  items: SearchResult[];
}

export interface ForecastPoint {
  date: string;
  risk_score: number;
  risk_level: RiskLevel;
  metric_label: string;
  metric_value: number | null;
}

export interface HistoryPoint {
  date: string;
  value: number;
}

export interface LocationResponse {
  hazard: Hazard;
  source_mode: SourceMode;
  last_updated: string;
  location: {
    slug: string;
    name: string;
    country: string;
    lat: number;
    lon: number;
  };
  headline: string;
  hazard_description: string;
  score_explainer: string;
  summary_cards: InsightCard[];
  forecast: ForecastPoint[];
  history: HistoryPoint[];
  peers: RankingItem[];
}
