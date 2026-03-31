import { ExplorePageContent } from "@/components/explore-page-content";
import { getMap, getMetadata, getOverview, getRankings } from "@/lib/api";
import type { Hazard } from "@/lib/types";

export const dynamic = "force-dynamic";

function normalizeHazard(value?: string): Hazard {
  if (value === "flood" || value === "heatwave") {
    return value;
  }
  return "drought";
}

export default async function ExplorePage({
  searchParams,
}: {
  searchParams: Promise<{ hazard?: string }>;
}) {
  const params = await searchParams;
  const hazard = normalizeHazard(params.hazard);

  const [metadata, overview, map, cityRankings, countryRankings] = await Promise.all([
    getMetadata(),
    getOverview(hazard),
    getMap(hazard),
    getRankings(hazard, "city"),
    getRankings(hazard, "country"),
  ]);

  return (
    <ExplorePageContent
      metadata={metadata}
      overview={overview}
      map={map}
      cityRankings={cityRankings}
      countryRankings={countryRankings}
      hazard={hazard}
    />
  );
}
