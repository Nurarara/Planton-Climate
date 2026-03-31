import { render, screen } from "@testing-library/react";

import { ExplorePageContent } from "@/components/explore-page-content";
import {
  sampleMap,
  sampleMetadata,
  sampleOverview,
  sampleRankings,
} from "@/lib/sample-data";

describe("ExplorePageContent", () => {
  it("renders the explorer dashboard and rankings", () => {
    render(
      <ExplorePageContent
        metadata={sampleMetadata}
        overview={sampleOverview("flood")}
        map={sampleMap("flood")}
        cityRankings={sampleRankings("flood", "city")}
        countryRankings={sampleRankings("flood", "country")}
        hazard="flood"
      />,
    );

    expect(screen.getByText(/flood risk explorer/i)).toBeInTheDocument();
    expect(screen.getByText(/Latest signal field/i)).toBeInTheDocument();
    expect(screen.getByText(/Top cities/i)).toBeInTheDocument();
    expect(screen.getByText(/Top countries/i)).toBeInTheDocument();
  });
});
