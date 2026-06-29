import type { AdvisorMe } from "@/lib/types";
import Sidebar from "./Sidebar";

interface Props {
  advisor: AdvisorMe;
  householdCount: number;
  children: React.ReactNode;
}

/**
 * Authenticated app shell: fixed navy sidebar (248px) + scrollable main area.
 * All children receive the full remaining viewport width.
 */
export default function AppShell({ advisor, householdCount, children }: Props) {
  return (
    <div
      style={{
        display: "flex",
        minHeight: "100vh",
        background: "var(--color-bg)",
      }}
    >
      <Sidebar advisor={advisor} householdCount={householdCount} />

      {/* Main content offset by sidebar width */}
      <main
        style={{
          marginLeft: "var(--sidebar-width)",
          flex: 1,
          minWidth: 0,
          overflowY: "auto",
        }}
      >
        {children}
      </main>
    </div>
  );
}
