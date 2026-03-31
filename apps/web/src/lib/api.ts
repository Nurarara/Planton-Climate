import {
  sampleLocation,
  sampleMap,
  sampleMetadata,
  sampleOverview,
  sampleRankings,
  sampleSearch,
} from "@/lib/sample-data";
import type {
  Hazard,
  LocationResponse,
  MapResponse,
  MetadataResponse,
  OverviewResponse,
  RankingsResponse,
  SearchResponse,
} from "@/lib/types";

const DEFAULT_API_BASE_URL = "http://127.0.0.1:8000";

function getApiBaseUrl() {
  return process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL;
}

async function fetchApi<T>(path: string, fallback: T): Promise<T> {
  try {
    const response = await fetch(`${getApiBaseUrl()}${path}`, {
      cache: "no-store",
      signal: AbortSignal.timeout(2500),
    });

    if (!response.ok) {
      throw new Error(`Request failed for ${path} with ${response.status}`);
    }

    return (await response.json()) as T;
  } catch {
    return fallback;
  }
}

export async function getMetadata(): Promise<MetadataResponse> {
  return fetchApi("/v1/metadata", sampleMetadata);
}

export async function getOverview(hazard: Hazard): Promise<OverviewResponse> {
  return fetchApi(`/v1/overview?hazard=${hazard}`, sampleOverview(hazard));
}

export async function getMap(hazard: Hazard): Promise<MapResponse> {
  return fetchApi(`/v1/map?hazard=${hazard}`, sampleMap(hazard));
}

export async function getRankings(
  hazard: Hazard,
  scope: "city" | "country",
): Promise<RankingsResponse> {
  return fetchApi(
    `/v1/rankings?hazard=${hazard}&scope=${scope}`,
    sampleRankings(hazard, scope),
  );
}

export async function getLocation(
  slug: string,
  hazard: Hazard,
): Promise<LocationResponse> {
  return fetchApi(
    `/v1/locations/${slug}?hazard=${hazard}`,
    sampleLocation(slug, hazard),
  );
}

export async function searchLocations(query: string): Promise<SearchResponse> {
  const fallback = {
    query,
    items: sampleSearch.items.filter((item) =>
      `${item.name} ${item.country}`.toLowerCase().includes(query.toLowerCase()),
    ),
  };

  return fetchApi(`/v1/search?q=${encodeURIComponent(query)}`, fallback);
}
