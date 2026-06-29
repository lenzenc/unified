import { User, ArrowRight } from "lucide-react";

export default function SiteHeader() {
  return (
    <header
      className="sticky top-0 z-50 w-full"
      style={{
        background: "var(--white)",
        borderBottom: "1px solid var(--color-border)",
      }}
    >
      <div
        className="mx-auto flex h-16 items-center justify-between px-6"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Logo */}
        <div className="flex items-center gap-3">
          <div
            className="flex h-9 w-9 items-center justify-center rounded-lg text-sm font-bold"
            style={{ background: "var(--accent)", color: "var(--white)" }}
          >
            U
          </div>
          <div>
            <div
              className="text-base font-semibold leading-tight"
              style={{ color: "var(--text-primary)", letterSpacing: "-0.01em" }}
            >
              Unified
            </div>
            <div
              className="text-[10px] font-semibold uppercase tracking-widest leading-none"
              style={{ color: "var(--text-muted)", letterSpacing: "0.08em" }}
            >
              Advisory Platform
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav className="hidden md:flex items-center gap-7">
          {NAV_LINKS.map((link) => (
            <a
              key={link}
              href="#"
              className="text-sm font-medium transition-colors"
              style={{ color: "var(--text-secondary)" }}
            >
              {link}
            </a>
          ))}
        </nav>

        {/* Actions */}
        <div className="flex items-center gap-3">
          <a
            href="/client-login"
            className="hidden md:flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-sm font-medium transition-colors"
            style={{
              border: "1px solid var(--color-border-strong)",
              color: "var(--text-secondary)",
            }}
          >
            <User size={14} strokeWidth={1.75} />
            Client Login
          </a>
          <a
            href="/login"
            className="flex items-center gap-1.5 rounded-lg px-4 py-2 text-sm font-semibold transition-colors"
            style={{
              background: "var(--accent)",
              color: "var(--white)",
            }}
          >
            Advisor Login
            <ArrowRight size={14} strokeWidth={2} />
          </a>
        </div>
      </div>
    </header>
  );
}

const NAV_LINKS = ["Platform", "Why Unified", "Resources", "Company"];
