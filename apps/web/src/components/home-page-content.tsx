import Link from "next/link";

import { RiskLegend } from "@/components/risk-legend";
import type { MetadataResponse, OverviewResponse } from "@/lib/types";

interface HomePageContentProps {
  metadata: MetadataResponse;
  overview: OverviewResponse;
}

export function HomePageContent({ metadata, overview }: HomePageContentProps) {
  const readingCards = [
    {
      title: "What this project is",
      copy: metadata.description,
    },
    {
      title: "What the dashboard shows",
      copy: "A global map, ranked locations, short trends, and location detail pages that turn climate model outputs into something more readable.",
    },
    {
      title: "How to use it",
      copy: "Choose a hazard, scan the map, compare the ranked places, then open a city profile for context before reading the methodology.",
    },
    {
      title: "What the scores mean",
      copy: "Risk scores express relative signal intensity within the model output. They are indicators for exploration, not warnings from an emergency authority.",
    },
  ];

  return (
    <main>
      <section className="hero-section">
        <div className="site-shell hero-grid">
          <div className="hero-copy">
            <p className="eyebrow">Public Explorer</p>
            <h1>
              Climate risk intelligence that explains itself before it asks you to trust it.
            </h1>
            <p className="hero-text">
              Planton Climate is a public-facing explorer for drought, flood, and heatwave
              signals. It blends open climate data, multi-hazard model outputs, and guided
              product design so people can see what is happening, what it means, and how to
              read it.
            </p>
            <div className="hero-actions">
              <Link href="/explore" className="button-primary">
                Explore Live Risk
              </Link>
              <Link href="/methodology" className="button-secondary">
                Read Methodology
              </Link>
            </div>
          </div>

          <div className="hero-snapshot">
            <div className="snapshot-card">
              <p className="eyebrow">Refresh</p>
              <h2>{metadata.refresh.last_updated}</h2>
              <p>{metadata.refresh.cadence}</p>
              <p>Source mode: {metadata.refresh.source_mode}</p>
            </div>
            <div className="snapshot-card">
              <p className="eyebrow">Latest signals</p>
              {overview.latest_signals.map((signal) => (
                <div key={signal.title} className="signal-row">
                  <strong>{signal.metric}</strong>
                  <div>
                    <p>{signal.title}</p>
                    <span>{signal.detail}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell">
          <div className="section-heading">
            <p className="eyebrow">How To Read The Dashboard</p>
            <h2>Start with orientation, not with the map.</h2>
          </div>
          <div className="info-grid">
            {readingCards.map((card) => (
              <article key={card.title} className="glass-card">
                <h3>{card.title}</h3>
                <p>{card.copy}</p>
              </article>
            ))}
          </div>
          <div className="legend-shell">
            <p className="eyebrow">Risk legend</p>
            <RiskLegend hazard="drought" />
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell">
          <div className="section-heading">
            <p className="eyebrow">What Each Hazard Means</p>
            <h2>Three lenses, one reading discipline.</h2>
          </div>
          <div className="hazard-card-grid">
            {metadata.hazards.map((hazard) => (
              <article key={hazard.id} className="hazard-card">
                <span
                  className="hazard-accent"
                  style={{ backgroundColor: hazard.accent }}
                />
                <h3>{hazard.label}</h3>
                <p>{hazard.description}</p>
                <small>{hazard.score_explainer}</small>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell">
          <div className="section-heading">
            <p className="eyebrow">Latest Signals</p>
            <h2>The strongest live clues in the latest refresh.</h2>
          </div>
          <div className="signal-grid">
            {overview.latest_signals.map((signal) => (
              <Link key={signal.title} href={signal.href} className="signal-card">
                <strong>{signal.metric}</strong>
                <h3>{signal.title}</h3>
                <p>{signal.detail}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell methodology-preview">
          <div>
            <p className="eyebrow">Data Sources And Limits</p>
            <h2>Open climate data, model-based summaries, and visible limits.</h2>
            <ul className="copy-list">
              {metadata.sources.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
            <ul className="copy-list muted">
              {metadata.limits.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
          <div className="methodology-card">
            <p className="eyebrow">Methodology Preview</p>
            <p>
              The methodology page explains source datasets, score interpretation, local
              versus cloud-backed data mode, and why Planton Climate should be read as a
              planning-oriented explorer rather than an operational warning system.
            </p>
            <Link href="/methodology" className="button-secondary">
              Open Methodology
            </Link>
          </div>
        </div>
      </section>
    </main>
  );
}
