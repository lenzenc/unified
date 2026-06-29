import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * Decode the JWT payload (without signature verification) to read the `typ`
 * claim. This is a fast routing check only — the page itself re-validates the
 * token with the backend as the real auth gate.
 */
function decodeTokenType(token: string): string | null {
  try {
    const payloadB64 = token.split(".")[1];
    if (!payloadB64) return null;
    const json = Buffer.from(payloadB64, "base64url").toString("utf-8");
    const parsed = JSON.parse(json) as { typ?: string };
    return parsed.typ ?? null;
  } catch {
    return null;
  }
}

export function proxy(request: NextRequest) {
  const { pathname } = request.nextUrl;

  if (pathname.startsWith("/dashboard")) {
    const session = request.cookies.get("advisor_session");
    if (!session?.value || decodeTokenType(session.value) !== "advisor") {
      return NextResponse.redirect(new URL("/login", request.url));
    }
  }

  if (pathname.startsWith("/portal")) {
    const session = request.cookies.get("client_session");
    if (!session?.value || decodeTokenType(session.value) !== "client") {
      return NextResponse.redirect(new URL("/client-login", request.url));
    }
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/dashboard/:path*", "/portal/:path*"],
};
