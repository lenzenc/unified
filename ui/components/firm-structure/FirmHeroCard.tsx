import { firmInitials, formatAum } from "@/lib/format";
import type { FirmRead } from "@/lib/types";
import StatusBadge from "./StatusBadge";

interface Props {
  firm: FirmRead;
}

function FieldGroup({
  label,
  children,
}: {
  label: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-0.5">
      <span
        style={{
          fontSize: "var(--text-2xs)",
          fontWeight: "var(--weight-semibold)",
          color: "var(--text-tertiary)",
          textTransform: "uppercase",
          letterSpacing: "0.07em",
        }}
      >
        {label}
      </span>
      <span
        style={{
          fontSize: "var(--text-sm)",
          color: "var(--text-primary)",
          fontWeight: "var(--weight-medium)",
        }}
      >
        {children}
      </span>
    </div>
  );
}

export default function FirmHeroCard({ firm }: Props) {
  const hq = firm.address
    ? [firm.address.street, firm.address.city, firm.address.state, firm.address.zip]
        .filter(Boolean)
        .join(", ")
    : null;

  return (
    <div
      className="rounded-xl p-6"
      style={{
        background: "var(--color-surface)",
        boxShadow: "var(--shadow-card)",
        border: "1px solid var(--color-border)",
      }}
    >
      {/* Top row: logo + identity + status */}
      <div className="flex items-start gap-4">
        {/* Firm logo tile */}
        <div
          className="flex items-center justify-center rounded-xl shrink-0"
          style={{
            width: 56,
            height: 56,
            background: "linear-gradient(135deg, var(--navy-700), var(--navy-900))",
            fontSize: "var(--text-xl)",
            fontWeight: "var(--weight-bold)",
            color: "var(--amber-400)",
            letterSpacing: "-0.02em",
          }}
        >
          {firmInitials(firm.name)}
        </div>

        {/* Name + badges */}
        <div className="flex flex-1 flex-col gap-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <h2
              style={{
                fontSize: "var(--text-xl)",
                fontWeight: "var(--weight-bold)",
                color: "var(--text-primary)",
                letterSpacing: "var(--tracking-tight)",
              }}
            >
              {firm.name}
            </h2>
            {firm.firm_type && (
              <span
                className="rounded px-1.5 py-0.5 text-xs font-semibold"
                style={{
                  background: "var(--spec-wealth-surface)",
                  color: "var(--spec-wealth-text)",
                  fontSize: "var(--text-xs)",
                  fontWeight: "var(--weight-semibold)",
                }}
              >
                {firm.firm_type}
              </span>
            )}
            <StatusBadge status={firm.status} />
          </div>
          {firm.legal_name && (
            <p
              style={{
                fontSize: "var(--text-sm)",
                color: "var(--text-tertiary)",
              }}
            >
              {firm.legal_name}
            </p>
          )}
        </div>
      </div>

      {/* Divider */}
      <div
        className="my-5"
        style={{ height: 1, background: "var(--color-border)" }}
      />

      {/* Field grid — two rows */}
      <div className="grid gap-x-8 gap-y-4" style={{ gridTemplateColumns: "repeat(4, 1fr)" }}>
        <FieldGroup label="CRD Number">
          {firm.crd_number ?? "—"}
        </FieldGroup>

        <FieldGroup label="Assets Under Mgmt">
          {formatAum(firm.aum)}
        </FieldGroup>

        <FieldGroup label="Email">
          {firm.email ? (
            <a
              href={`mailto:${firm.email}`}
              style={{ color: "var(--accent-link)" }}
            >
              {firm.email}
            </a>
          ) : (
            "—"
          )}
        </FieldGroup>

        <FieldGroup label="Phone">
          {firm.phone ?? "—"}
        </FieldGroup>

        <FieldGroup label="Website">
          {firm.website ? (
            <a
              href={firm.website}
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: "var(--accent-link)" }}
            >
              {firm.website.replace(/^https?:\/\//, "")}
            </a>
          ) : (
            "—"
          )}
        </FieldGroup>

        <FieldGroup label="Headquarters">
          {hq ?? "—"}
        </FieldGroup>
      </div>
    </div>
  );
}
