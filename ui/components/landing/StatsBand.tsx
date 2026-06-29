export default function StatsBand() {
  return (
    <section
      style={{
        background: "linear-gradient(160deg, var(--navy-800) 0%, var(--navy-900) 100%)",
      }}
    >
      <div
        className="mx-auto px-6 py-16"
        style={{ maxWidth: "var(--content-max)" }}
      >
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8 text-center">
          {STATS.map((stat, i) => (
            <div key={stat.label}>
              <div className="flex flex-col items-center gap-1.5">
                {i > 0 && (
                  <div className="hidden lg:block absolute" />
                )}
                <div
                  className="font-bold leading-none"
                  style={{
                    fontSize: "clamp(32px, 3.5vw, 44px)",
                    color: "var(--white)",
                    letterSpacing: "-0.025em",
                  }}
                >
                  {stat.value}
                </div>
                <div
                  className="text-sm font-medium"
                  style={{ color: "rgba(241,245,249,0.6)" }}
                >
                  {stat.label}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

const STATS = [
  { value: "$48B", label: "Assets on platform" },
  { value: "1,200", label: "Advisory firms" },
  { value: "9,000", label: "Advisors" },
  { value: "210k", label: "Households served" },
];
