import { ArrowRight, ShieldCheck } from "lucide-react";
import ImagePlaceholder from "./ImagePlaceholder";

export default function Hero() {
  return (
    <section
      style={{
        background: "linear-gradient(160deg, var(--amber-50) 0%, var(--white) 55%)",
      }}
    >
      <div
        className="mx-auto px-6 py-20 grid grid-cols-1 lg:grid-cols-2 gap-12 items-center"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Left — copy */}
        <div>
          {/* Eyebrow pill */}
          <div className="inline-flex items-center gap-2 rounded-full px-3.5 py-1.5 mb-6">
            <span
              className="text-[11px] font-bold uppercase tracking-widest"
              style={{
                background: "var(--amber-100)",
                color: "var(--accent)",
                padding: "4px 10px",
                borderRadius: "9999px",
                letterSpacing: "0.08em",
              }}
            >
              Wealth Management Platform
            </span>
          </div>

          {/* Headline */}
          <h1
            className="font-bold leading-tight mb-5"
            style={{
              fontSize: "clamp(36px, 4vw, 52px)",
              color: "var(--text-primary)",
              letterSpacing: "-0.025em",
              lineHeight: 1.1,
            }}
          >
            One platform for advisors and the families they serve.
          </h1>

          {/* Sub */}
          <p
            className="mb-8 leading-relaxed"
            style={{
              fontSize: "17px",
              color: "var(--text-secondary)",
              maxWidth: "480px",
            }}
          >
            Unified brings your firm, practices, advisors, and households into a
            single structure — so every client is served by exactly the right team.
          </p>

          {/* Buttons */}
          <div className="flex items-center gap-3 mb-12">
            <a
              href="#"
              className="inline-flex items-center gap-2 rounded-lg px-5 py-3 text-sm font-semibold"
              style={{
                background: "var(--accent)",
                color: "var(--white)",
                boxShadow: "var(--shadow-button)",
              }}
            >
              See the platform
              <ArrowRight size={15} strokeWidth={2} />
            </a>
            <a
              href="/client-login"
              className="inline-flex items-center gap-2 rounded-lg px-5 py-3 text-sm font-semibold"
              style={{
                border: "1px solid var(--color-border-strong)",
                color: "var(--text-primary)",
              }}
            >
              Client login
            </a>
          </div>

          {/* Inline stats */}
          <div className="flex items-center gap-8">
            {HERO_STATS.map((stat, i) => (
              <div key={stat.label}>
                <div className="flex items-center gap-6">
                  {i > 0 && (
                    <div
                      className="h-8 w-px"
                      style={{ background: "var(--color-border)" }}
                    />
                  )}
                  <div>
                    <div
                      className="font-bold leading-none mb-0.5"
                      style={{
                        fontSize: "22px",
                        color: "var(--text-primary)",
                        letterSpacing: "-0.02em",
                      }}
                    >
                      {stat.value}
                    </div>
                    <div
                      className="text-xs"
                      style={{ color: "var(--text-tertiary)" }}
                    >
                      {stat.label}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right — image placeholder + badge */}
        <div className="relative">
          <ImagePlaceholder
            label="Drop a hero image"
            sublabel="or browse files"
            style={{ height: "420px" }}
          />

          {/* Floating SOC 2 badge */}
          <div
            className="absolute bottom-6 left-6 flex items-center gap-3 rounded-xl px-4 py-3"
            style={{
              background: "var(--white)",
              boxShadow: "var(--shadow-card)",
              border: "1px solid var(--color-border)",
            }}
          >
            <div
              className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg"
              style={{ background: "#eef2ff" }}
            >
              <ShieldCheck size={18} style={{ color: "#4338ca" }} strokeWidth={1.75} />
            </div>
            <div>
              <div
                className="text-sm font-semibold leading-tight"
                style={{ color: "var(--text-primary)" }}
              >
                SOC 2 Type II
              </div>
              <div
                className="text-xs"
                style={{ color: "var(--text-tertiary)" }}
              >
                Enterprise-grade security
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

const HERO_STATS = [
  { value: "$48B", label: "Assets on platform" },
  { value: "1,200", label: "Advisory firms" },
  { value: "9,000", label: "Advisors" },
];
