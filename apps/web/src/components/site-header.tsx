import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="site-shell flex items-center justify-between gap-6 py-6">
        <Link href="/" className="brand-lockup">
          <span className="brand-orb" />
          <span>
            <strong>Planton Climate</strong>
            <span className="brand-subtitle">Public Climate Risk Explorer</span>
          </span>
        </Link>

        <nav className="nav-row">
          <Link href="/explore">Explore</Link>
          <Link href="/methodology">Methodology</Link>
        </nav>
      </div>
    </header>
  );
}
