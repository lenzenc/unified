"use client";

import { useActionState } from "react";
import { useFormStatus } from "react-dom";
import { loginAction, type LoginState } from "@/app/login/actions";

function SubmitButton() {
  const { pending } = useFormStatus();
  return (
    <button
      type="submit"
      disabled={pending}
      className="w-full rounded-lg px-4 py-2.5 text-sm font-semibold transition-opacity disabled:opacity-60"
      style={{
        background: "var(--accent)",
        color: "var(--white)",
        boxShadow: "var(--shadow-button)",
      }}
    >
      {pending ? "Signing in…" : "Sign in"}
    </button>
  );
}

export default function LoginForm() {
  const [state, action] = useActionState<LoginState, FormData>(
    loginAction,
    undefined
  );

  return (
    <form action={action} className="flex flex-col gap-4">
      {/* Error banner */}
      {state?.error && (
        <div
          className="rounded-lg px-4 py-3 text-sm"
          style={{
            background: "#fff1f2",
            border: "1px solid #fecdd3",
            color: "#be123c",
          }}
          role="alert"
        >
          {state.error}
        </div>
      )}

      {/* Email */}
      <div className="flex flex-col gap-1.5">
        <label
          htmlFor="email"
          className="text-xs font-semibold uppercase tracking-wide"
          style={{ color: "var(--text-tertiary)", letterSpacing: "0.06em" }}
        >
          Email address
        </label>
        <input
          id="email"
          name="email"
          type="email"
          autoComplete="email"
          required
          placeholder="you@summitwealthadvisors.example.com"
          className="w-full rounded-lg px-3.5 py-2.5 text-sm outline-none"
          style={{
            border: "1px solid var(--color-border-field)",
            background: "var(--white)",
            color: "var(--text-primary)",
          }}
        />
      </div>

      {/* Password */}
      <div className="flex flex-col gap-1.5">
        <label
          htmlFor="password"
          className="text-xs font-semibold uppercase tracking-wide"
          style={{ color: "var(--text-tertiary)", letterSpacing: "0.06em" }}
        >
          Password
        </label>
        <input
          id="password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
          placeholder="••••••••"
          className="w-full rounded-lg px-3.5 py-2.5 text-sm outline-none"
          style={{
            border: "1px solid var(--color-border-field)",
            background: "var(--white)",
            color: "var(--text-primary)",
          }}
        />
      </div>

      <SubmitButton />
    </form>
  );
}
