import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { signOutAction } from "@/app/client-login/actions";

export const metadata = {
  title: "Portal — Unified",
};

const BACKEND_URL = process.env.BACKEND_URL ?? "http://localhost:8000";

export default async function PortalPage() {
  const jar = await cookies();
  const token = jar.get("client_session")?.value;

  if (!token) {
    redirect("/client-login");
  }

  const res = await fetch(`${BACKEND_URL}/api/v1/client/auth/me`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });

  if (!res.ok) {
    redirect("/client-login");
  }

  const client = (await res.json()) as { first_name: string; last_name: string };

  return (
    <div
      className="flex min-h-screen flex-col items-center justify-center"
      style={{ background: "#000" }}
    >
      <p
        className="font-semibold"
        style={{ color: "#fff", fontSize: "20px" }}
      >
        Hello, {client.first_name}.
      </p>

      <form action={signOutAction} className="mt-8">
        <button
          type="submit"
          className="text-xs"
          style={{ color: "rgba(255,255,255,0.35)" }}
        >
          Sign out
        </button>
      </form>
    </div>
  );
}
