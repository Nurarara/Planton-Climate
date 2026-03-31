import { HomePageContent } from "@/components/home-page-content";
import { getMetadata, getOverview } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const [metadata, overview] = await Promise.all([
    getMetadata(),
    getOverview("drought"),
  ]);

  return <HomePageContent metadata={metadata} overview={overview} />;
}
