import { LocationPageContent } from "@/components/location-page-content";
import { getLocation } from "@/lib/api";
import type { Hazard } from "@/lib/types";

export const dynamic = "force-dynamic";

function normalizeHazard(value?: string): Hazard {
  if (value === "flood" || value === "heatwave") {
    return value;
  }
  return "drought";
}

export default async function LocationPage({
  params,
  searchParams,
}: {
  params: Promise<{ slug: string }>;
  searchParams: Promise<{ hazard?: string }>;
}) {
  const { slug } = await params;
  const resolvedSearch = await searchParams;
  const hazard = normalizeHazard(resolvedSearch.hazard);
  const detail = await getLocation(slug, hazard);

  return <LocationPageContent detail={detail} hazard={hazard} />;
}
