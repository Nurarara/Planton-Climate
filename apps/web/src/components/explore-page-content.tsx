import Link from "next/link";

import { ClimateMap } from "@/components/climate-map";
import { HazardSwitcher } from "@/components/hazard-switcher";
import { LocationSearch } from "@/components/location-search";
import { RiskLegend } from "@/components/risk-legend";
import { TrendChart } from "@/components/trend-chart";
import type {
  Hazard,
  MapResponse,
  MetadataResponse,
  OverviewResponse,
  RankingsResponse,
} from "@/lib/types";

interface ExplorePageContentProps {
  metadata: MetadataResponse;
  overview: OverviewResponse;
  map: MapResponse;
  cityRankings: RankingsResponse;
  countryRankings: RankingsResponse;
  hazard: Hazard;
}

export function ExplorePageContent({
  metadata,
  overview,
  map,
  cityRankings,
  countryRankings,
  hazard,
}: ExplorePageContentProps) {
  const hazardMeta = metadata.hazards.find((item) => item.id === hazard);

  return (
    <main className="page-stack">
      <section className="section-block">
        <div className="site-shell">
          <div className="page-header">
            <div>
              <p className="eyebrow">Explorer</p>
              <h1>{hazardMeta?.label} risk explorer</h1>
              <p className="hero-text">
                Switch hazards, inspect the latest modeled map, compare ranked locations,
                and use location search when you want a more specific story.
              </p>
            </div>
            <div className="compact-meta">
              <span>Updated {overview.last_updated}</span>
              <span>{overview.source_mode} mode</span>
            </div>
          </div>

          <HazardSwitcher currentHazard={hazard} basePath="/explore" />
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell dashboard-grid">
          <div className="glass-card">
            <div className="card-header-row">
              <div>
                <p className="eyebrow">Global map</p>
                <h2>Latest signal field</h2>
              </div>
              <div className="compact-meta">
                <span>Date {map.selected_date}</span>
              </div>
            </div>
            <ClimateMap points={map.points} hazard={hazard} />
            <RiskLegend hazard={hazard} />
          </div>

          <div className="glass-card">
            <p className="eyebrow">How to use this view</p>
            <div className="copy-stack">
              {metadata.how_to_use.map((item) => (
                <p key={item}>{item}</p>
              ))}
            </div>
            <LocationSearch hazard={hazard} />
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell metric-grid">
          {overview.insight_cards.map((card) => (
            <article key={card.title} className="metric-card">
              <p className="eyebrow">{card.title}</p>
              <h2>{card.value}</h2>
              <p>{card.detail}</p>
            </article>
          ))}
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell dashboard-grid">
          <div className="glass-card">
            <p className="eyebrow">Trend</p>
            <h2>How the latest week is moving</h2>
            <TrendChart points={overview.trend} />
          </div>

          <div className="glass-card">
            <p className="eyebrow">Signal board</p>
            <div className="signal-grid compact">
              {overview.latest_signals.map((signal) => (
                <Link key={signal.title} href={signal.href} className="signal-card">
                  <strong>{signal.metric}</strong>
                  <h3>{signal.title}</h3>
                  <p>{signal.detail}</p>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell dashboard-grid">
          <div className="glass-card">
            <p className="eyebrow">Top cities</p>
            <div className="ranking-list">
              {cityRankings.items.map((item) => (
                <Link
                  key={item.name}
                  href={`/location/${item.slug}?hazard=${hazard}`}
                  className="ranking-row"
                >
                  <div>
                    <strong>{item.name}</strong>
                    <p>{item.country}</p>
                  </div>
                  <span>{item.risk_score.toFixed(2)}</span>
                </Link>
              ))}
            </div>
          </div>

          <div className="glass-card">
            <p className="eyebrow">Top countries</p>
            <div className="ranking-list">
              {countryRankings.items.map((item) => (
                <div key={item.name} className="ranking-row">
                  <div>
                    <strong>{item.name}</strong>
                    <p>{item.description}</p>
                  </div>
                  <span>{item.risk_score.toFixed(2)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
