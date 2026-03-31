import Link from "next/link";

import { HazardSwitcher } from "@/components/hazard-switcher";
import type { Hazard, LocationResponse } from "@/lib/types";

interface LocationPageContentProps {
  detail: LocationResponse;
  hazard: Hazard;
}

export function LocationPageContent({
  detail,
  hazard,
}: LocationPageContentProps) {
  return (
    <main className="page-stack">
      <section className="section-block">
        <div className="site-shell">
          <div className="page-header">
            <div>
              <p className="eyebrow">Location profile</p>
              <h1>
                {detail.location.name}, {detail.location.country}
              </h1>
              <p className="hero-text">{detail.headline}</p>
            </div>
            <div className="compact-meta">
              <span>{detail.last_updated}</span>
              <span>{detail.source_mode} mode</span>
            </div>
          </div>

          <HazardSwitcher
            currentHazard={hazard}
            basePath={`/location/${detail.location.slug}`}
          />
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell metric-grid">
          {detail.summary_cards.map((card) => (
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
            <p className="eyebrow">What it means</p>
            <h2>Interpret the signal before the score.</h2>
            <div className="copy-stack">
              <p>{detail.hazard_description}</p>
              <p>{detail.score_explainer}</p>
            </div>
          </div>

          <div className="glass-card">
            <p className="eyebrow">Coordinates</p>
            <h2>
              {detail.location.lat.toFixed(1)}, {detail.location.lon.toFixed(1)}
            </h2>
            <p>
              This location page combines the city forecast track, the available local
              history series, and a short peer list to help you read the signal in
              context rather than as a single number.
            </p>
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell dashboard-grid">
          <div className="glass-card">
            <p className="eyebrow">Forecast</p>
            <div className="forecast-list">
              {detail.forecast.map((point) => (
                <div key={point.date} className="forecast-row">
                  <div>
                    <strong>{point.date}</strong>
                    <p>{point.metric_label}</p>
                  </div>
                  <div className="forecast-meta">
                    <span>{point.metric_value?.toFixed(2) ?? "n/a"}</span>
                    <span>{point.risk_score.toFixed(2)}</span>
                    <small>{point.risk_level}</small>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card">
            <p className="eyebrow">History</p>
            <div className="history-bars">
              {detail.history.map((point) => (
                <div key={point.date} className="history-bar-row">
                  <span>{point.date.slice(5)}</span>
                  <div className="history-bar-track">
                    <span
                      className="history-bar-fill"
                      style={{ width: `${Math.min(point.value * 4, 100)}%` }}
                    />
                  </div>
                  <strong>{point.value.toFixed(1)}</strong>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell">
          <div className="section-heading">
            <p className="eyebrow">Nearby Context</p>
            <h2>Peer locations worth comparing.</h2>
          </div>
          <div className="signal-grid compact">
            {detail.peers.map((peer) => (
              <Link
                key={peer.slug ?? peer.name}
                href={`/location/${peer.slug}?hazard=${hazard}`}
                className="signal-card"
              >
                <strong>{peer.risk_score.toFixed(2)}</strong>
                <h3>{peer.name}</h3>
                <p>{peer.description}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}
