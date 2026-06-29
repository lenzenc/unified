import { Building2, Users, Share2, Monitor, ArrowRight } from "lucide-react";

export default function PlatformGrid() {
  return (
    <section style={{ background: "var(--color-bg)" }}>
      <div
        className="mx-auto px-6 py-20"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Section header */}
        <div className="flex items-end justify-between mb-10">
          <div>
            <p
              className="text-[11px] font-bold uppercase tracking-widest mb-3"
              style={{ color: "var(--accent)", letterSpacing: "0.1em" }}
            >
              The Platform
            </p>
            <h2
              className="font-bold"
              style={{
                fontSize: "clamp(26px, 2.8vw, 34px)",
                color: "var(--text-primary)",
                letterSpacing: "-0.02em",
              }}
            >
              Everything your firm runs on.
            </h2>
          </div>
          <a
            href="#"
            className="hidden md:flex items-center gap-1.5 text-sm font-semibold"
            style={{ color: "var(--accent)" }}
          >
            Open the console
            <ArrowRight size={14} strokeWidth={2} />
          </a>
        </div>

        {/* Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {PLATFORM_CARDS.map((card) => {
            const Icon = card.icon;
            return (
              <div
                key={card.title}
                className="rounded-2xl p-6 flex flex-col gap-4"
                style={{
                  background: "var(--white)",
                  border: "1px solid var(--color-border)",
                  boxShadow: "var(--shadow-xs)",
                }}
              >
                <div
                  className="flex h-11 w-11 items-center justify-center rounded-xl"
                  style={{ background: "var(--amber-100)" }}
                >
                  <Icon size={20} style={{ color: "var(--accent)" }} strokeWidth={1.75} />
                </div>
                <div>
                  <h3
                    className="font-semibold mb-2"
                    style={{ fontSize: "15px", color: "var(--text-primary)" }}
                  >
                    {card.title}
                  </h3>
                  <p
                    className="text-sm leading-relaxed"
                    style={{ color: "var(--text-secondary)" }}
                  >
                    {card.body}
                  </p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

const PLATFORM_CARDS = [
  {
    icon: Building2,
    title: "Firm & Practice Management",
    body: "Model your firm, its practices, and office locations in one clear structure.",
  },
  {
    icon: Users,
    title: "Advisor Directory",
    body: "Manage advisors, titles, specialties, and CRD records across the firm.",
  },
  {
    icon: Share2,
    title: "Household Teams",
    body: "Assign lead advisors and specialists to every client household.",
  },
  {
    icon: Monitor,
    title: "Client Portal",
    body: "Give clients a clean view of their portfolio and advisory team.",
  },
];
