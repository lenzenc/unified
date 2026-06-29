// Formatting helpers for the Meridian Advisor Console UI.

/** Format an AUM decimal (from API) as a human-readable string, e.g. $4.25B */
export function formatAum(value: number | string | null | undefined): string {
  if (value == null || value === "") return "—";
  const n = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(n)) return "—";
  if (n >= 1_000_000_000) return `$${(n / 1_000_000_000).toFixed(2)}B`;
  if (n >= 1_000_000) return `$${(n / 1_000_000).toFixed(2)}M`;
  if (n >= 1_000) return `$${(n / 1_000).toFixed(1)}K`;
  return `$${n.toFixed(0)}`;
}

/** Return 2-letter uppercase initials from a first + last name. */
export function initials(first?: string | null, last?: string | null): string {
  return ((first?.[0] ?? "") + (last?.[0] ?? "")).toUpperCase();
}

/** Return 2-letter uppercase initials from a multi-word firm name. */
export function firmInitials(name: string): string {
  const words = name.trim().split(/\s+/);
  if (words.length === 1) return name.slice(0, 2).toUpperCase();
  return (words[0][0] + words[1][0]).toUpperCase();
}

export interface SpecialtyTokens {
  surface: string;
  text: string;
}

const SPECIALTY_MAP: Record<string, SpecialtyTokens> = {
  "Wealth Management":    { surface: "var(--spec-wealth-surface)",     text: "var(--spec-wealth-text)" },
  "Investment Management":{ surface: "var(--spec-wealth-surface)",     text: "var(--spec-wealth-text)" },
  "Tax Planning":         { surface: "var(--spec-tax-surface)",        text: "var(--spec-tax-text)" },
  "Estate Planning":      { surface: "var(--spec-estate-surface)",     text: "var(--spec-estate-text)" },
  "Insurance Planning":   { surface: "var(--spec-insurance-surface)",  text: "var(--spec-insurance-text)" },
  "Retirement Planning":  { surface: "var(--spec-retirement-surface)", text: "var(--spec-retirement-text)" },
  "Financial Planning":   { surface: "var(--spec-retirement-surface)", text: "var(--spec-retirement-text)" },
  "Business Planning":    { surface: "var(--spec-wealth-surface)",     text: "var(--spec-wealth-text)" },
};

const NEUTRAL_SPECIALTY: SpecialtyTokens = {
  surface: "var(--slate-100)",
  text: "var(--slate-600)",
};

/** Return CSS variable strings for a specialty chip's bg + text color. */
export function specialtyChipTokens(specialty: string): SpecialtyTokens {
  return SPECIALTY_MAP[specialty] ?? NEUTRAL_SPECIALTY;
}

export interface StatusTokens {
  surface: string;
  text: string;
  dot: string;
}

/** Return CSS variable strings for a RecordStatus badge. */
export function statusTokens(status: string | null | undefined): StatusTokens {
  switch (status) {
    case "Active":
      return {
        surface: "var(--status-active-surface)",
        text:    "var(--status-active-text)",
        dot:     "var(--status-active-dot)",
      };
    case "Inactive":
      return {
        surface: "var(--status-inactive-surface)",
        text:    "var(--status-inactive-text)",
        dot:     "var(--status-inactive-dot)",
      };
    case "Archived":
      return {
        surface: "var(--status-archived-surface)",
        text:    "var(--status-archived-text)",
        dot:     "var(--status-archived-dot)",
      };
    default:
      return {
        surface: "var(--status-inactive-surface)",
        text:    "var(--status-inactive-text)",
        dot:     "var(--status-inactive-dot)",
      };
  }
}
