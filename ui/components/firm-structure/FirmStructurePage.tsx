import { Download } from "lucide-react";
import type { AdvisorRead, FirmRead, PracticeWithAdvisors } from "@/lib/types";
import FirmHeroCard from "./FirmHeroCard";
import KpiCards from "./KpiCards";
import PracticesAdvisorsTabs from "./PracticesAdvisorsTabs";

interface Props {
  firm: FirmRead;
  practices: PracticeWithAdvisors[];
  advisors: AdvisorRead[];
  activeHouseholdCount: number;
}

export default function FirmStructurePage({
  firm,
  practices,
  advisors,
  activeHouseholdCount,
}: Props) {
  return (
    <div
      className="flex flex-col"
      style={{
        maxWidth: "var(--content-max)",
        margin: "0 auto",
        padding: "32px 32px 48px",
        width: "100%",
      }}
    >
      {/* Page header */}
      <div className="flex items-start justify-between mb-6">
        <div className="flex flex-col gap-1">
          <p
            style={{
              fontSize: "var(--text-xs)",
              fontWeight: "var(--weight-semibold)",
              color: "var(--text-tertiary)",
              textTransform: "uppercase",
              letterSpacing: "0.07em",
            }}
          >
            Firm Structure
          </p>
          <h1
            style={{
              fontSize: "var(--text-3xl)",
              fontWeight: "var(--weight-bold)",
              color: "var(--text-primary)",
              letterSpacing: "var(--tracking-tight)",
            }}
          >
            {firm.name}
          </h1>
        </div>

        <button
          className="flex items-center gap-2 rounded-lg px-4 py-2"
          style={{
            border: "1px solid var(--color-border)",
            background: "var(--color-surface)",
            color: "var(--text-secondary)",
            fontSize: "var(--text-sm)",
            fontWeight: "var(--weight-medium)",
            cursor: "pointer",
            boxShadow: "var(--shadow-xs)",
          }}
        >
          <Download size={15} strokeWidth={2} />
          Export
        </button>
      </div>

      {/* Firm hero card */}
      <FirmHeroCard firm={firm} />

      {/* KPI strip */}
      <div className="mt-5">
        <KpiCards
          aum={firm.aum}
          practiceCount={practices.length}
          advisorCount={advisors.length}
          activeHouseholdCount={activeHouseholdCount}
        />
      </div>

      {/* Practices / Advisors tabs */}
      <div className="mt-8">
        <PracticesAdvisorsTabs practices={practices} advisors={advisors} />
      </div>
    </div>
  );
}
