export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="site-shell grid gap-4 py-8 md:grid-cols-[1.4fr_1fr]">
        <div>
          <p className="eyebrow">Planton Climate</p>
          <p className="footer-copy">
            Built as a public explorer for reading drought, flood, and heatwave signals
            with more context, stronger storytelling, and clearer limits.
          </p>
        </div>

        <div className="footer-meta">
          <p>Scores are planning indicators, not official warnings.</p>
          <p>Designed for public exploration, comparison, and methodology transparency.</p>
        </div>
      </div>
    </footer>
  );
}
