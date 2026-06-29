import { Check, ArrowRight } from "lucide-react";

export default function TwoWaysIn() {
  return (
    <section style={{ background: "var(--color-bg)" }}>
      <div
        className="mx-auto px-6 py-20"
        style={{ maxWidth: "var(--content-max)" }}
      >
        {/* Section header */}
        <div className="text-center mb-12">
          <p
            className="text-xs font-bold uppercase tracking-widest mb-3"
            style={{ color: "var(--accent)", letterSpacing: "0.1em" }}
          >
            Secure Access
          </p>
          <h2
            className="font-bold mb-4"
            style={{
              fontSize: "clamp(28px, 3vw, 38px)",
              color: "var(--text-primary)",
              letterSpacing: "-0.02em",
            }}
          >
            Two ways in.
          </h2>
          <p
            style={{
              fontSize: "16px",
              color: "var(--text-secondary)",
              maxWidth: "500px",
              margin: "0 auto",
            }}
          >
            Whether you run the firm or you&apos;re the client, your home on
            Unified is one click away.
          </p>
        </div>

        {/* Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Advisor card — navy */}
          <div
            className="rounded-2xl p-8 flex flex-col"
            style={{
              background: "linear-gradient(160deg, var(--navy-800) 0%, var(--navy-900) 100%)",
            }}
          >
            <p
              className="text-[11px] font-bold uppercase tracking-widest mb-4"
              style={{ color: "var(--amber-400)", letterSpacing: "0.1em" }}
            >
              For Advisors
            </p>
            <h3
              className="font-bold mb-3"
              style={{
                fontSize: "24px",
                color: "var(--white)",
                letterSpacing: "-0.015em",
              }}
            >
              The Advisor Console
            </h3>
            <p
              className="mb-6 leading-relaxed"
              style={{ fontSize: "15px", color: "rgba(241,245,249,0.72)" }}
            >
              Manage your firm structure, practices, and advisor teams — and
              assign the right specialists to every household.
            </p>
            <ul className="flex flex-col gap-2.5 mb-8">
              {ADVISOR_CHECKLIST.map((item) => (
                <li key={item} className="flex items-center gap-2.5">
                  <div
                    className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                    style={{ background: "rgba(246,177,74,0.18)" }}
                  >
                    <Check size={11} style={{ color: "var(--amber-400)" }} strokeWidth={2.5} />
                  </div>
                  <span
                    className="text-sm"
                    style={{ color: "rgba(241,245,249,0.85)" }}
                  >
                    {item}
                  </span>
                </li>
              ))}
            </ul>
            <div className="mt-auto">
              <a
                href="/login"
                className="inline-flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold"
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

          {/* Client card — white */}
          <div
            className="rounded-2xl p-8 flex flex-col"
            style={{
              background: "var(--white)",
              border: "1px solid var(--color-border)",
              boxShadow: "var(--shadow-card)",
            }}
          >
            <p
              className="text-[11px] font-bold uppercase tracking-widest mb-4"
              style={{ color: "var(--text-tertiary)", letterSpacing: "0.1em" }}
            >
              For Clients
            </p>
            <h3
              className="font-bold mb-3"
              style={{
                fontSize: "24px",
                color: "var(--text-primary)",
                letterSpacing: "-0.015em",
              }}
            >
              Your Portfolio
            </h3>
            <p
              className="mb-6 leading-relaxed"
              style={{ fontSize: "15px", color: "var(--text-secondary)" }}
            >
              Review performance, statements, and documents — and see the
              advisory team working on your behalf.
            </p>
            <ul className="flex flex-col gap-2.5 mb-8">
              {CLIENT_CHECKLIST.map((item) => (
                <li key={item} className="flex items-center gap-2.5">
                  <div
                    className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full"
                    style={{ background: "var(--accent-soft)" }}
                  >
                    <Check size={11} style={{ color: "var(--accent)" }} strokeWidth={2.5} />
                  </div>
                  <span className="text-sm" style={{ color: "var(--text-secondary)" }}>
                    {item}
                  </span>
                </li>
              ))}
            </ul>
            <div className="mt-auto">
              <a
                href="/client-login"
                className="inline-flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-semibold"
                style={{
                  background: "var(--navy-800)",
                  color: "var(--white)",
                }}
              >
                Client Login
                <ArrowRight size={14} strokeWidth={2} />
              </a>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

const ADVISOR_CHECKLIST = [
  "Firm & practice management",
  "Household advisory teams",
  "Specialty & CRD records",
];

const CLIENT_CHECKLIST = [
  "Portfolio & performance",
  "Statements & documents",
  "Your advisory team",
];
