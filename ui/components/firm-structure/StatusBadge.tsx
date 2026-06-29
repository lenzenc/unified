import { statusTokens } from "@/lib/format";

interface Props {
  status?: string | null;
}

/** Colored pill badge for RecordStatus ("Active", "Inactive", "Archived"). */
export default function StatusBadge({ status }: Props) {
  const tokens = statusTokens(status);
  const label = status ?? "Unknown";

  return (
    <span
      className="inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium"
      style={{
        background: tokens.surface,
        color: tokens.text,
        fontSize: "var(--text-xs)",
        fontWeight: "var(--weight-medium)",
      }}
    >
      <span
        style={{
          width: 6,
          height: 6,
          borderRadius: "50%",
          background: tokens.dot,
          flexShrink: 0,
          display: "inline-block",
        }}
      />
      {label}
    </span>
  );
}
