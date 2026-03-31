import { render, screen } from "@testing-library/react";

import { HomePageContent } from "@/components/home-page-content";
import { sampleMetadata, sampleOverview } from "@/lib/sample-data";

describe("HomePageContent", () => {
  it("renders onboarding copy for how to use the dashboard", () => {
    render(
      <HomePageContent
        metadata={sampleMetadata}
        overview={sampleOverview("drought")}
      />,
    );

    expect(
      screen.getByText(
        /Climate risk intelligence that explains itself before it asks you to trust it/i,
      ),
    ).toBeInTheDocument();
    expect(screen.getByText(/How To Read The Dashboard/i)).toBeInTheDocument();
    expect(screen.getByText(/What this project is/i)).toBeInTheDocument();
    expect(screen.getByText(/What the scores mean/i)).toBeInTheDocument();
  });
});
