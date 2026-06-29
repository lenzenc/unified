import ClientLoginForm from "@/components/auth/ClientLoginForm";

export const metadata = {
  title: "Client Sign In — Unified",
};

export default function ClientLoginPage() {
  return (
    <div
      className="flex min-h-screen items-center justify-center px-4 py-16"
      style={{
        background:
          "linear-gradient(160deg, var(--amber-50) 0%, var(--white) 55%)",
      }}
    >
      <div
        className="w-full max-w-sm rounded-2xl p-8"
        style={{
          background: "var(--white)",
          border: "1px solid var(--color-border)",
          boxShadow: "var(--shadow-card)",
        }}
      >
        {/* Logo */}
        <div className="flex items-center gap-2.5 mb-8">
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
              className="text-[10px] font-semibold uppercase leading-none"
              style={{ color: "var(--text-muted)", letterSpacing: "0.08em" }}
            >
              Advisory Platform
            </div>
          </div>
        </div>

        {/* Heading */}
        <div className="mb-6">
          <h1
            className="font-bold mb-1"
            style={{
              fontSize: "22px",
              color: "var(--text-primary)",
              letterSpacing: "-0.015em",
            }}
          >
            Client sign in
          </h1>
          <p className="text-sm" style={{ color: "var(--text-secondary)" }}>
            Access your portfolio and advisory team.
          </p>
        </div>

        <ClientLoginForm />

        <p
          className="mt-5 text-center text-xs"
          style={{ color: "var(--text-muted)" }}
        >
          Are you an advisor?{" "}
          <a
            href="/login"
            className="font-medium"
            style={{ color: "var(--accent)" }}
          >
            Advisor login →
          </a>
        </p>
      </div>
    </div>
  );
}
