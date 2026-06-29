import { ArrowRight } from "lucide-react";

export default function CtaBanner() {
  return (
    <section style={{ background: "var(--color-bg)" }}>
      <div
        className="mx-auto px-6 py-16"
        style={{ maxWidth: "var(--content-max)" }}
      >
        <div
          className="rounded-2xl px-10 py-14 text-center"
          style={{
            background: "linear-gradient(160deg, var(--navy-800) 0%, var(--navy-900) 100%)",
          }}
        >
          <h2
            className="font-bold mb-4"
            style={{
              fontSize: "clamp(26px, 3vw, 36px)",
              color: "var(--white)",
              letterSpacing: "-0.02em",
            }}
          >
            Bring your whole firm onto Unified.
          </h2>
          <p
            className="mb-8 mx-auto"
            style={{
              fontSize: "16px",
              color: "rgba(241,245,249,0.7)",
              maxWidth: "480px",
            }}
          >
            Sign in to your console, or open the client portal to check on your
            portfolio.
          </p>
          <div className="flex items-center justify-center gap-3 flex-wrap">
            <a
              href="#"
              className="inline-flex items-center gap-2 rounded-lg px-6 py-3 text-sm font-semibold"
              style={{
                background: "var(--accent)",
                color: "var(--white)",
                boxShadow: "var(--shadow-button)",
              }}
            >
              Advisor Login
              <ArrowRight size={14} strokeWidth={2} />
            </a>
            <a
              href="/client-login"
              className="inline-flex items-center gap-2 rounded-lg px-6 py-3 text-sm font-semibold"
              style={{
                border: "1px solid rgba(255,255,255,0.2)",
                color: "rgba(241,245,249,0.9)",
              }}
            >
              Client Login
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
