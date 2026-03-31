import type {
  Hazard,
  LocationResponse,
  MapResponse,
  MetadataResponse,
  OverviewResponse,
  RankingsResponse,
  SearchResponse,
} from "@/lib/types";

const colors = {
  drought: "#C88A2D",
  flood: "#2389B8",
  heatwave: "#D96746",
} as const;

export const sampleMetadata: MetadataResponse = {
  project_name: "Planton Climate",
  tagline: "A public climate risk explorer for drought, flood, and heatwave signals.",
  description:
    "Planton Climate helps the public read model-based climate risk signals through a guided explorer that combines maps, rankings, and location-level context.",
  refresh: {
    cadence: "Daily refresh",
    last_updated: "2025-10-30",
    source_mode: "fallback",
  },
  hazards: [
    {
      id: "drought",
      label: "Drought",
      accent: colors.drought,
      description: "Dryness and water stress signals across the latest climate model snapshot.",
      score_explainer: "Higher drought scores point to relatively drier projected conditions.",
    },
    {
      id: "flood",
      label: "Flood",
      accent: colors.flood,
      description: "Rainfall and saturation pressure signals tied to flood risk patterns.",
      score_explainer: "Higher flood scores point to relatively wetter projected conditions.",
    },
    {
      id: "heatwave",
      label: "Heatwave",
      accent: colors.heatwave,
      description: "Heat stress signals derived from projected temperature patterns.",
      score_explainer: "Higher heatwave scores point to stronger projected heat stress.",
    },
  ],
  sources: ["NASA POWER", "Open-Meteo", "Derived hazard models"],
  limits: [
    "Scores are indicators, not emergency alerts.",
    "Open climate datasets vary by refresh time and coverage.",
    "Local detail pages are strongest where city pipeline outputs exist.",
  ],
  how_to_use: [
    "Choose a hazard to change the risk lens.",
    "Start with the global view, then inspect specific cities.",
    "Use rankings to compare countries and cities quickly.",
    "Read the methodology before making decisions from the scores.",
  ],
};

export const sampleOverview = (hazard: Hazard): OverviewResponse => ({
  hazard,
  source_mode: "fallback",
  last_updated: "2025-10-30",
  insight_cards: [
    {
      title: "Mean global risk",
      value: hazard === "drought" ? "0.42" : hazard === "flood" ? "0.37" : "0.48",
      detail: "Average score across the latest global grid snapshot.",
      tone: "calm",
    },
    {
      title: "High-risk share",
      value: hazard === "drought" ? "18.4%" : hazard === "flood" ? "14.1%" : "21.7%",
      detail: "Share of latest points currently classified as High risk.",
      tone: "urgent",
    },
    {
      title: "Active hotspots",
      value: hazard === "drought" ? "274" : hazard === "flood" ? "219" : "301",
      detail: "Locations above the 85th percentile of the latest distribution.",
      tone: "watch",
    },
  ],
  trend: [
    { date: "2025-10-24", mean_risk: 0.24, high_risk_share: 8.1 },
    { date: "2025-10-25", mean_risk: 0.28, high_risk_share: 10.6 },
    { date: "2025-10-26", mean_risk: 0.31, high_risk_share: 12.8 },
    { date: "2025-10-27", mean_risk: 0.34, high_risk_share: 13.4 },
    { date: "2025-10-28", mean_risk: 0.37, high_risk_share: 15.1 },
    { date: "2025-10-29", mean_risk: 0.4, high_risk_share: 16.7 },
    { date: "2025-10-30", mean_risk: 0.42, high_risk_share: 18.4 },
  ],
  top_countries: [
    {
      name: "India",
      slug: null,
      country: "India",
      risk_score: 0.81,
      risk_level: null,
      description: "Country-level mean signal in the latest snapshot.",
    },
    {
      name: "Japan",
      slug: null,
      country: "Japan",
      risk_score: 0.77,
      risk_level: null,
      description: "Country-level mean signal in the latest snapshot.",
    },
    {
      name: "United States",
      slug: null,
      country: "United States",
      risk_score: 0.71,
      risk_level: null,
      description: "Country-level mean signal in the latest snapshot.",
    },
  ],
  top_locations: [
    {
      name: "London",
      slug: "london",
      country: "UK",
      risk_score: 0.9,
      risk_level: "High",
      description: "Strong city-level signal in the current pipeline.",
    },
    {
      name: "New York",
      slug: "new_york",
      country: "USA",
      risk_score: 0.83,
      risk_level: "High",
      description: "Strong city-level signal in the current pipeline.",
    },
    {
      name: "Tokyo",
      slug: "tokyo",
      country: "Japan",
      risk_score: 0.76,
      risk_level: "High",
      description: "Strong city-level signal in the current pipeline.",
    },
  ],
  latest_signals: [
    {
      title: "Peak hotspot",
      metric: hazard === "drought" ? "0.94" : hazard === "flood" ? "0.91" : "0.97",
      detail: "Strongest signal in the latest global snapshot.",
      href: `/explore?hazard=${hazard}`,
    },
    {
      title: "Leading country",
      metric: "India",
      detail: "Highest country-level mean score in the latest refresh.",
      href: `/explore?hazard=${hazard}`,
    },
    {
      title: "Leading city",
      metric: "London",
      detail: "Highest city-level signal in the current local model run.",
      href: `/location/london?hazard=${hazard}`,
    },
  ],
});

export const sampleMap = (hazard: Hazard): MapResponse => ({
  hazard,
  source_mode: "fallback",
  last_updated: "2025-10-30",
  selected_date: "2025-10-30",
  points: [
    { date: "2025-10-30", lat: 51.5, lon: -0.1, risk_score: 0.9, risk_level: "High" },
    { date: "2025-10-30", lat: 40.7, lon: -74.0, risk_score: 0.83, risk_level: "High" },
    { date: "2025-10-30", lat: 35.6, lon: 139.6, risk_score: 0.76, risk_level: "High" },
    { date: "2025-10-30", lat: 28.6, lon: 77.2, risk_score: 0.59, risk_level: "Medium" },
    { date: "2025-10-30", lat: 19.0, lon: 72.8, risk_score: 0.51, risk_level: "Medium" },
    { date: "2025-10-30", lat: 2.0, lon: 15.0, risk_score: 0.46, risk_level: "Medium" },
    { date: "2025-10-30", lat: -24.0, lon: 133.0, risk_score: 0.38, risk_level: "Medium" },
    { date: "2025-10-30", lat: -34.0, lon: -58.0, risk_score: 0.24, risk_level: "Low" },
  ],
});

export const sampleRankings = (
  hazard: Hazard,
  scope: "city" | "country",
): RankingsResponse => ({
  hazard,
  scope,
  source_mode: "fallback",
  last_updated: "2025-10-30",
  items:
    scope === "city"
      ? sampleOverview(hazard).top_locations
      : sampleOverview(hazard).top_countries,
});

export const sampleSearch: SearchResponse = {
  query: "",
  items: [
    { name: "London", slug: "london", country: "UK", kind: "city" },
    { name: "New York", slug: "new_york", country: "USA", kind: "city" },
    { name: "Tokyo", slug: "tokyo", country: "Japan", kind: "city" },
    { name: "Delhi", slug: "delhi", country: "India", kind: "city" },
    { name: "Mumbai", slug: "mumbai", country: "India", kind: "city" },
  ],
};

export const sampleLocation = (
  slug: string,
  hazard: Hazard,
): LocationResponse => ({
  hazard,
  source_mode: "fallback",
  last_updated: "2025-10-30",
  location: {
    slug,
    name: slug === "new_york" ? "New York" : slug === "tokyo" ? "Tokyo" : "London",
    country: slug === "new_york" ? "USA" : slug === "tokyo" ? "Japan" : "UK",
    lat: slug === "new_york" ? 40.7 : slug === "tokyo" ? 35.6 : 51.5,
    lon: slug === "new_york" ? -74.0 : slug === "tokyo" ? 139.6 : -0.1,
  },
  headline: "This location is currently showing a strong modeled climate risk signal.",
  hazard_description: sampleMetadata.hazards.find((item) => item.id === hazard)?.description ?? "",
  score_explainer: sampleMetadata.hazards.find((item) => item.id === hazard)?.score_explainer ?? "",
  summary_cards: sampleOverview(hazard).insight_cards,
  forecast: [
    { date: "2025-10-24", risk_score: 0.62, risk_level: "Medium", metric_label: "Projected risk metric", metric_value: 18.4 },
    { date: "2025-10-25", risk_score: 0.68, risk_level: "High", metric_label: "Projected risk metric", metric_value: 19.2 },
    { date: "2025-10-26", risk_score: 0.73, risk_level: "High", metric_label: "Projected risk metric", metric_value: 20.1 },
    { date: "2025-10-27", risk_score: 0.79, risk_level: "High", metric_label: "Projected risk metric", metric_value: 21.4 },
    { date: "2025-10-28", risk_score: 0.83, risk_level: "High", metric_label: "Projected risk metric", metric_value: 22.0 },
  ],
  history: [
    { date: "2025-09-28", value: 14.1 },
    { date: "2025-10-05", value: 15.6 },
    { date: "2025-10-12", value: 16.3 },
    { date: "2025-10-19", value: 17.7 },
    { date: "2025-10-26", value: 18.8 },
  ],
  peers: sampleOverview(hazard).top_locations.filter((item) => item.slug !== slug),
});
