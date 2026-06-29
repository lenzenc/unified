export default function SiteFooter() {
  return (
    <footer
      style={{
        background: "linear-gradient(180deg, var(--navy-850) 0%, var(--navy-900) 100%)",
      }}
    >
      <div
        className="mx-auto px-6 pt-16 pb-8"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Top row — logo + tagline + columns */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-12 mb-12">
          {/* Brand */}
          <div className="lg:col-span-2">
            <div className="flex items-center gap-2.5 mb-4">
              <div
                className="flex h-8 w-8 items-center justify-center rounded-lg text-sm font-bold"
                style={{ background: "var(--accent)", color: "var(--white)" }}
              >
                U
              </div>
              <span
                className="text-base font-semibold"
                style={{ color: "var(--white)" }}
              >
                Unified
              </span>
            </div>
            <p
              className="text-sm leading-relaxed"
              style={{ color: "rgba(148,163,184,0.8)", maxWidth: "300px" }}
            >
              The operating platform for advisory firms and the clients they
              serve. Firm structure, advisor teams, and client access — unified.
            </p>
          </div>

          {/* Link columns */}
          {FOOTER_COLUMNS.map((col) => (
            <div key={col.heading}>
              <h4
                className="text-[10px] font-bold uppercase tracking-widest mb-4"
                style={{ color: "rgba(148,163,184,0.55)", letterSpacing: "0.1em" }}
              >
                {col.heading}
              </h4>
              <ul className="flex flex-col gap-2.5">
                {col.links.map((link) => (
                  <li key={link.label}>
                    <a
                      href={link.href}
                      className="text-sm"
                      style={{ color: "rgba(148,163,184,0.72)" }}
                    >
                      {link.label}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom bar */}
        <div
          className="flex flex-col md:flex-row items-center justify-between gap-4 pt-6"
          style={{ borderTop: "1px solid rgba(255,255,255,0.07)" }}
        >
          <p
            className="text-xs"
            style={{ color: "rgba(148,163,184,0.45)" }}
          >
            © 2026 Unified Technologies, Inc. All rights reserved.
          </p>
          <div className="flex items-center gap-5">
            {["Privacy", "Terms", "Security"].map((item) => (
              <a
                key={item}
                href="#"
                className="text-xs"
                style={{ color: "rgba(148,163,184,0.45)" }}
              >
                {item}
              </a>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
}

const FOOTER_COLUMNS = [
  {
    heading: "Platform",
    links: [
      { label: "Firm management", href: "#" },
      { label: "Advisor teams", href: "#" },
      { label: "Client portal", href: "#" },
      { label: "Security", href: "#" },
    ],
  },
  {
    heading: "Access",
    links: [
      { label: "Advisor login", href: "/login" },
      { label: "Client login", href: "/client-login" },
      { label: "Request a demo", href: "#" },
    ],
  },
  {
    heading: "Contact",
    links: [
      { label: "(415) 555-0420", href: "#" },
      { label: "hello@unifiedhq.com", href: "#" },
      { label: "548 Market Street", href: "#" },
      { label: "Suite 1900", href: "#" },
      { label: "San Francisco, CA 94104", href: "#" },
    ],
  },
];
