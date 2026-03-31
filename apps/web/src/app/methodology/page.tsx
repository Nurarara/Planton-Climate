import { getMetadata } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function MethodologyPage() {
  const metadata = await getMetadata();

  return (
    <main className="page-stack">
      <section className="section-block">
        <div className="site-shell">
          <div className="page-header">
            <div>
              <p className="eyebrow">Methodology</p>
              <h1>How Planton Climate builds and explains its signals</h1>
              <p className="hero-text">
                Planton Climate is designed to be transparent about what it knows, what it
                estimates, and what should still be validated elsewhere.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell info-grid">
          <article className="glass-card">
            <h2>Source datasets</h2>
            <ul className="copy-list">
              {metadata.sources.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="glass-card">
            <h2>Interpretation rules</h2>
            <ul className="copy-list">
              {metadata.how_to_use.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
          <article className="glass-card">
            <h2>Important limits</h2>
            <ul className="copy-list">
              {metadata.limits.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </article>
        </div>
      </section>

      <section className="section-block">
        <div className="site-shell dashboard-grid">
          <article className="glass-card">
            <p className="eyebrow">Pipeline shape</p>
            <h2>Ingestion, feature engineering, forecasting, then public interpretation.</h2>
            <div className="copy-stack">
              <p>
                The legacy Python pipeline ingests open climate data, computes hazard
                features, produces drought, flood, and heatwave outputs, and syncs those
                artifacts into cloud-backed or fallback-readable storage.
              </p>
              <p>
                V2 adds a clean API layer and a public product layer so the final
                experience can separate raw data plumbing from public explanation.
              </p>
            </div>
          </article>

          <article className="glass-card">
            <p className="eyebrow">Trust boundary</p>
            <h2>What this product is not</h2>
            <div className="copy-stack">
              <p>
                Planton Climate is not an emergency alerting service, not a replacement for
                local agencies, and not a guarantee of event occurrence.
              </p>
              <p>
                It is a structured reading surface for climate risk signals that should help
                users explore patterns, compare places, and understand where closer review
                is warranted.
              </p>
            </div>
          </article>
        </div>
      </section>
    </main>
  );
}
