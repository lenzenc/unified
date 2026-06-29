import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import type {
  AdvisorMe,
  FirmRead,
  PaginatedResponse,
  PracticeRead,
  AdvisorRead,
  PracticeWithAdvisors,
} from "@/lib/types";
import AppShell from "@/components/app-shell/AppShell";
import FirmStructurePage from "@/components/firm-structure/FirmStructurePage";

export const metadata = {
  title: "Firm Structure — Unified",
};

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

async function apiFetch<T>(path: string, token: string): Promise<T> {
  const res = await fetch(`${BACKEND_URL}${path}`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`API ${path} returned ${res.status}`);
  return res.json() as Promise<T>;
}

export default async function DashboardPage() {
  const jar = await cookies();
  const token = jar.get("advisor_session")?.value;

  if (!token) {
    redirect("/login");
  }

  // 1. Verify session and get advisor identity (includes firm_id)
  let advisor: AdvisorMe;
  try {
    advisor = await apiFetch<AdvisorMe>("/api/v1/auth/me", token);
  } catch {
    redirect("/login");
  }

  // 2. Fetch firm data, practices, advisors, and active household count in parallel
  const firmId = advisor.firm_id;
  const [firm, practicesPage, advisorsPage, householdsPage] = await Promise.all([
    apiFetch<FirmRead>(`/api/v1/firms/${firmId}`, token),
    apiFetch<PaginatedResponse<PracticeRead>>(
      `/api/v1/firms/${firmId}/practices?limit=500`,
      token
    ),
    apiFetch<PaginatedResponse<AdvisorRead>>(
      `/api/v1/firms/${firmId}/advisors?limit=500`,
      token
    ),
    apiFetch<PaginatedResponse<unknown>>(
      `/api/v1/households/?status=Active&limit=1`,
      token
    ),
  ]);

  const practices: PracticeRead[] = practicesPage.items;
  const advisors: AdvisorRead[] = advisorsPage.items;
  const activeHouseholdCount = householdsPage.total;

  // 3. Join advisors onto their practices for the cards (client-side group)
  const advisorsByPractice: Record<string, AdvisorRead[]> = {};
  for (const adv of advisors) {
    const pid = adv.practice_id ?? "__none__";
    if (!advisorsByPractice[pid]) advisorsByPractice[pid] = [];
    advisorsByPractice[pid].push(adv);
  }

  const practicesWithAdvisors: PracticeWithAdvisors[] = practices.map((p) => ({
    ...p,
    advisors: advisorsByPractice[p.id] ?? [],
  }));

  return (
    <AppShell advisor={advisor} householdCount={activeHouseholdCount}>
      <FirmStructurePage
        firm={firm}
        practices={practicesWithAdvisors}
        advisors={advisors}
        activeHouseholdCount={activeHouseholdCount}
      />
    </AppShell>
  );
}
