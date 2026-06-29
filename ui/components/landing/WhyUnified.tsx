import ImagePlaceholder from "./ImagePlaceholder";

export default function WhyUnified() {
  return (
    <section style={{ background: "var(--white)" }}>
      <div
        className="mx-auto px-6 py-20 grid grid-cols-1 lg:grid-cols-2 gap-14 items-center"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Left — image placeholder */}
        <ImagePlaceholder
          label="Drop a product or team photo"
          sublabel="or browse files"
          style={{ height: "460px" }}
        />

        {/* Right — copy */}
        <div>
          <p
            className="text-[11px] font-bold uppercase tracking-widest mb-3"
            style={{ color: "var(--accent)", letterSpacing: "0.1em" }}
          >
            Why Unified
          </p>
          <h2
            className="font-bold mb-5"
            style={{
              fontSize: "clamp(26px, 2.8vw, 34px)",
              color: "var(--text-primary)",
              letterSpacing: "-0.02em",
              lineHeight: 1.15,
            }}
          >
            Built for how advisory firms actually work.
          </h2>
          <p
            className="mb-10 leading-relaxed"
            style={{ fontSize: "15.5px", color: "var(--text-secondary)" }}
          >
            Real firms have practices, specialists, and shared clients. Unified
            models that structure natively — a lead advisor supported by tax,
            estate, insurance, and retirement specialists on every household.
          </p>

          {/* 2×2 feature grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
            {FEATURES.map((f) => (
              <div
                key={f.title}
                className="rounded-xl p-4"
                style={{
                  borderLeft: "3px solid var(--accent)",
                  background: "var(--amber-50)",
                }}
              >
                <h4
                  className="font-semibold mb-1"
                  style={{ fontSize: "14px", color: "var(--text-primary)" }}
                >
                  {f.title}
                </h4>
                <p
                  className="text-sm leading-relaxed"
                  style={{ color: "var(--text-secondary)" }}
                >
                  {f.body}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

const FEATURES = [
  {
    title: "Household teams",
    body: "Assign a lead plus specialists to every client.",
  },
  {
    title: "Role-based access",
    body: "Advisors and clients each see exactly what they should.",
  },
  {
    title: "Audit-ready records",
    body: "CRM, documents, and assignments, fully tracked.",
  },
  {
    title: "Built to scale",
    body: "From a solo RIA to a national enterprise.",
  },
];
