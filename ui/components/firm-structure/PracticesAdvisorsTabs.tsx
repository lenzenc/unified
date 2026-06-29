"use client";

import { useState, useMemo } from "react";
import { MapPin, ChevronRight, Search, Plus } from "lucide-react";
import type { AdvisorRead, PracticeWithAdvisors } from "@/lib/types";
import { initials, specialtyChipTokens } from "@/lib/format";
import StatusBadge from "./StatusBadge";

// ---------------------------------------------------------------------------
// AvatarChip — advisor initials tile colored by primary specialty
// ---------------------------------------------------------------------------
function AvatarChip({ advisor }: { advisor: AdvisorRead }) {
  const primarySpecialty = advisor.specialties?.[0] ?? "";
  const tokens = specialtyChipTokens(primarySpecialty);

  return (
    <div
      title={`${advisor.first_name} ${advisor.last_name}`}
      style={{
        width: 28,
        height: 28,
        borderRadius: "50%",
        background: tokens.surface,
        color: tokens.text,
        border: "2px solid var(--color-surface)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontSize: "var(--text-2xs)",
        fontWeight: "var(--weight-bold)",
        flexShrink: 0,
      }}
    >
      {initials(advisor.first_name, advisor.last_name)}
    </div>
  );
}

// ---------------------------------------------------------------------------
// PracticeCard
// ---------------------------------------------------------------------------
function PracticeCard({ practice }: { practice: PracticeWithAdvisors }) {
  const visibleAdvisors = practice.advisors.slice(0, 4);
  const overflow = practice.advisors.length - visibleAdvisors.length;

  return (
    <div
      className="rounded-xl flex flex-col"
      style={{
        background: "var(--color-surface)",
        border: "1px solid var(--color-border)",
        boxShadow: "var(--shadow-xs)",
        overflow: "hidden",
        cursor: "default",
        transition: "box-shadow 0.15s ease",
      }}
    >
      {/* Card header */}
      <div className="px-4 pt-4 pb-3 flex flex-col gap-2">
        <div className="flex items-start justify-between gap-2">
          <div className="flex flex-col gap-0.5 min-w-0">
            <span
              style={{
                fontSize: "var(--text-md)",
                fontWeight: "var(--weight-semibold)",
                color: "var(--text-primary)",
              }}
            >
              {practice.name}
            </span>
            {practice.office_location && (
              <span
                className="flex items-center gap-1"
                style={{
                  fontSize: "var(--text-xs)",
                  color: "var(--text-tertiary)",
                }}
              >
                <MapPin size={11} strokeWidth={2} />
                {practice.office_location}
              </span>
            )}
          </div>
          <StatusBadge status={practice.status} />
        </div>

        {practice.description && (
          <p
            style={{
              fontSize: "var(--text-sm)",
              color: "var(--text-secondary)",
              lineHeight: 1.5,
              display: "-webkit-box",
              WebkitLineClamp: 3,
              WebkitBoxOrient: "vertical" as const,
              overflow: "hidden",
            }}
          >
            {practice.description}
          </p>
        )}
      </div>

      {/* Card footer */}
      <div
        className="px-4 py-3 flex items-center justify-between mt-auto"
        style={{ borderTop: "1px solid var(--color-border)" }}
      >
        <div className="flex items-center gap-2">
          {/* Avatar chip stack */}
          <div className="flex" style={{ marginRight: 4 }}>
            {visibleAdvisors.map((adv, i) => (
              <div key={adv.id} style={{ marginLeft: i === 0 ? 0 : -8 }}>
                <AvatarChip advisor={adv} />
              </div>
            ))}
            {overflow > 0 && (
              <div
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: "50%",
                  background: "var(--slate-100)",
                  color: "var(--text-tertiary)",
                  border: "2px solid var(--color-surface)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: "var(--text-2xs)",
                  fontWeight: "var(--weight-bold)",
                  marginLeft: -8,
                  flexShrink: 0,
                }}
              >
                +{overflow}
              </div>
            )}
          </div>
          <span
            style={{
              fontSize: "var(--text-xs)",
              color: "var(--text-tertiary)",
            }}
          >
            {practice.advisors.length}{" "}
            {practice.advisors.length === 1 ? "advisor" : "advisors"}
          </span>
        </div>
        <ChevronRight
          size={16}
          strokeWidth={2}
          style={{ color: "var(--text-muted)" }}
        />
      </div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// AdvisorCard
// ---------------------------------------------------------------------------
function AdvisorCard({ advisor }: { advisor: AdvisorRead }) {
  const chips = (advisor.specialties ?? []).slice(0, 2);

  return (
    <div
      className="rounded-xl px-4 py-4 flex flex-col gap-2"
      style={{
        background: "var(--color-surface)",
        border: "1px solid var(--color-border)",
        boxShadow: "var(--shadow-xs)",
      }}
    >
      <div className="flex items-center gap-3">
        {/* Avatar */}
        <div
          style={{
            width: 38,
            height: 38,
            borderRadius: "50%",
            background: "linear-gradient(135deg, var(--navy-700), var(--navy-900))",
            color: "var(--amber-400)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "var(--text-sm)",
            fontWeight: "var(--weight-bold)",
            flexShrink: 0,
          }}
        >
          {initials(advisor.first_name, advisor.last_name)}
        </div>

        <div className="min-w-0">
          <p
            style={{
              fontSize: "var(--text-md)",
              fontWeight: "var(--weight-semibold)",
              color: "var(--text-primary)",
            }}
          >
            {advisor.first_name} {advisor.last_name}
          </p>
          {advisor.title && (
            <p
              style={{
                fontSize: "var(--text-xs)",
                color: "var(--text-tertiary)",
              }}
            >
              {advisor.title}
            </p>
          )}
        </div>
      </div>

      {chips.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {chips.map((spec) => {
            const tk = specialtyChipTokens(spec);
            return (
              <span
                key={spec}
                className="rounded-full px-2 py-0.5"
                style={{
                  background: tk.surface,
                  color: tk.text,
                  fontSize: "var(--text-2xs)",
                  fontWeight: "var(--weight-semibold)",
                }}
              >
                {spec}
              </span>
            );
          })}
        </div>
      )}

      {advisor.email && (
        <p
          style={{
            fontSize: "var(--text-xs)",
            color: "var(--text-tertiary)",
          }}
        >
          {advisor.email}
        </p>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// PracticesAdvisorsTabs — the only "use client" component
// ---------------------------------------------------------------------------
interface Props {
  practices: PracticeWithAdvisors[];
  advisors: AdvisorRead[];
}

export default function PracticesAdvisorsTabs({ practices, advisors }: Props) {
  const [activeTab, setActiveTab] = useState<"practices" | "advisors">(
    "practices"
  );
  const [search, setSearch] = useState("");

  const q = search.toLowerCase();

  const filteredPractices = useMemo(
    () =>
      q
        ? practices.filter(
            (p) =>
              p.name.toLowerCase().includes(q) ||
              (p.description ?? "").toLowerCase().includes(q) ||
              (p.office_location ?? "").toLowerCase().includes(q)
          )
        : practices,
    [practices, q]
  );

  const filteredAdvisors = useMemo(
    () =>
      q
        ? advisors.filter(
            (a) =>
              a.first_name.toLowerCase().includes(q) ||
              a.last_name.toLowerCase().includes(q) ||
              (a.title ?? "").toLowerCase().includes(q) ||
              (a.specialties ?? []).some((s) => s.toLowerCase().includes(q))
          )
        : advisors,
    [advisors, q]
  );

  const tabStyle = (tab: "practices" | "advisors"): React.CSSProperties => ({
    paddingBottom: 10,
    paddingTop: 4,
    paddingLeft: 2,
    paddingRight: 2,
    fontSize: "var(--text-sm)",
    fontWeight: "var(--weight-semibold)",
    color: activeTab === tab ? "var(--accent)" : "var(--text-secondary)",
    borderBottom: activeTab === tab
      ? "2px solid var(--accent)"
      : "2px solid transparent",
    cursor: "pointer",
    background: "none",
    border: "none",
    display: "flex",
    alignItems: "center",
    gap: 6,
    whiteSpace: "nowrap",
  });

  return (
    <div>
      {/* Tab bar */}
      <div
        style={{ borderBottom: "1px solid var(--color-border)", marginBottom: 20 }}
        className="flex items-end justify-between"
      >
        <div className="flex items-end gap-6">
          <button onClick={() => setActiveTab("practices")} style={tabStyle("practices")}>
            Practices
            <span
              style={{
                fontSize: "var(--text-xs)",
                fontWeight: "var(--weight-semibold)",
                color: activeTab === "practices" ? "var(--accent)" : "var(--text-muted)",
              }}
            >
              {practices.length}
            </span>
          </button>
          <button onClick={() => setActiveTab("advisors")} style={tabStyle("advisors")}>
            Advisors
            <span
              style={{
                fontSize: "var(--text-xs)",
                fontWeight: "var(--weight-semibold)",
                color: activeTab === "advisors" ? "var(--accent)" : "var(--text-muted)",
              }}
            >
              {advisors.length}
            </span>
          </button>
        </div>
      </div>

      {/* Search bar + Add Practice button */}
      <div className="flex items-center gap-3 mb-5">
        <div
          className="flex items-center gap-2 flex-1 rounded-lg px-3"
          style={{
            background: "var(--color-surface)",
            border: "1px solid var(--color-border-field)",
            height: 36,
            maxWidth: 320,
          }}
        >
          <Search
            size={14}
            strokeWidth={2}
            style={{ color: "var(--text-muted)", flexShrink: 0 }}
          />
          <input
            type="search"
            placeholder={activeTab === "practices" ? "Search practices…" : "Search advisors…"}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            style={{
              flex: 1,
              border: "none",
              outline: "none",
              background: "transparent",
              fontSize: "var(--text-sm)",
              color: "var(--text-primary)",
            }}
          />
        </div>

        {activeTab === "practices" && (
          <button
            className="flex items-center gap-1.5 rounded-lg px-3 py-2"
            style={{
              background: "var(--accent)",
              color: "var(--white)",
              fontSize: "var(--text-sm)",
              fontWeight: "var(--weight-semibold)",
              boxShadow: "var(--shadow-button)",
              border: "none",
              cursor: "pointer",
              height: 36,
              whiteSpace: "nowrap",
            }}
          >
            <Plus size={14} strokeWidth={2.5} />
            Add Practice
          </button>
        )}
      </div>

      {/* Card grid */}
      {activeTab === "practices" ? (
        filteredPractices.length > 0 ? (
          <div className="grid gap-4" style={{ gridTemplateColumns: "repeat(3, 1fr)" }}>
            {filteredPractices.map((p) => (
              <PracticeCard key={p.id} practice={p} />
            ))}
          </div>
        ) : (
          <p style={{ fontSize: "var(--text-sm)", color: "var(--text-tertiary)" }}>
            No practices match your search.
          </p>
        )
      ) : filteredAdvisors.length > 0 ? (
        <div className="grid gap-4" style={{ gridTemplateColumns: "repeat(3, 1fr)" }}>
          {filteredAdvisors.map((a) => (
            <AdvisorCard key={a.id} advisor={a} />
          ))}
        </div>
      ) : (
        <p style={{ fontSize: "var(--text-sm)", color: "var(--text-tertiary)" }}>
          No advisors match your search.
        </p>
      )}
    </div>
  );
}
