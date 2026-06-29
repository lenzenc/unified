import { formatAum } from "@/lib/format";

interface KpiCardProps {
  label: string;
  value: React.ReactNode;
}

function KpiCard({ label, value }: KpiCardProps) {
  return (
    <div
      className="rounded-xl px-5 py-4"
      style={{
        background: "var(--color-surface)",
        boxShadow: "var(--shadow-card)",
        border: "1px solid var(--color-border)",
      }}
    >
      <p
        style={{
          fontSize: "var(--text-xs)",
          fontWeight: "var(--weight-semibold)",
          color: "var(--text-tertiary)",
          textTransform: "uppercase",
          letterSpacing: "0.07em",
          marginBottom: 6,
        }}
      >
        {label}
      </p>
      <p
        style={{
          fontSize: "var(--text-3xl)",
          fontWeight: "var(--weight-bold)",
          color: "var(--text-primary)",
          letterSpacing: "var(--tracking-tight)",
        }}
      >
        {value}
      </p>
    </div>
  );
}

interface Props {
  aum: number | string | null | undefined;
  practiceCount: number;
  advisorCount: number;
  activeHouseholdCount: number;
}

export default function KpiCards({
  aum,
  practiceCount,
  advisorCount,
  activeHouseholdCount,
}: Props) {
  return (
    <div className="grid grid-cols-4 gap-4">
      <KpiCard label="Total AUM" value={formatAum(aum)} />
      <KpiCard label="Practices" value={practiceCount} />
      <KpiCard label="Advisors" value={advisorCount} />
      <KpiCard label="Active Households" value={activeHouseholdCount} />
    </div>
  );
}
