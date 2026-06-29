import { ArrowRight } from "lucide-react";
import ImagePlaceholder from "./ImagePlaceholder";

export default function Resources() {
  return (
    <section style={{ background: "var(--white)" }}>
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
              Resources
            </p>
            <h2
              className="font-bold"
              style={{
                fontSize: "clamp(26px, 2.8vw, 34px)",
                color: "var(--text-primary)",
                letterSpacing: "-0.02em",
              }}
            >
              From the Unified team.
            </h2>
          </div>
          <a
            href="#"
            className="hidden md:flex items-center gap-1.5 text-sm font-semibold"
            style={{ color: "var(--accent)" }}
          >
            View all
            <ArrowRight size={14} strokeWidth={2} />
          </a>
        </div>

        {/* Article cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {ARTICLES.map((article) => (
            <a
              key={article.title}
              href="#"
              className="group flex flex-col rounded-2xl overflow-hidden"
              style={{
                border: "1px solid var(--color-border)",
                boxShadow: "var(--shadow-xs)",
              }}
            >
              <ImagePlaceholder
                label="Drop article image"
                sublabel="or browse files"
                style={{ height: "180px", borderRadius: "0" }}
              />
              <div className="flex flex-col gap-2 p-5">
                <p
                  className="text-[10px] font-bold uppercase tracking-widest"
                  style={{ color: "var(--accent)", letterSpacing: "0.1em" }}
                >
                  {article.category}
                </p>
                <h3
                  className="font-semibold leading-snug"
                  style={{
                    fontSize: "15px",
                    color: "var(--text-primary)",
                    letterSpacing: "-0.01em",
                  }}
                >
                  {article.title}
                </h3>
                <p
                  className="text-xs mt-auto pt-2"
                  style={{ color: "var(--text-muted)" }}
                >
                  {article.meta}
                </p>
              </div>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}

const ARTICLES = [
  {
    category: "Product",
    title: "Designing advisor teams that scale with your firm",
    meta: "June 2026 · 4 min read",
  },
  {
    category: "Compliance",
    title: "Keeping CRD and specialty records audit-ready",
    meta: "May 2026 · 4 min read",
  },
  {
    category: "Best Practices",
    title: "Structuring practices for multi-office firms",
    meta: "May 2026 · 4 min read",
  },
];
