import { createCipheriv, createDecipheriv, createHash, hkdfSync, randomBytes } from "node:crypto";
import type { AstroCookies } from "astro";
import { getSecret } from "astro:env/server";

export type Session = { email: string; accessToken: string; expires: number };
type Pending = { state: string; verifier: string; expires: number };

const SESSION_COOKIE = "cs_admin";
const PENDING_COOKIE = "cs_admin_login";
const SCOPES = [
  "openid",
  "email",
  "https://www.googleapis.com/auth/analytics.readonly",
  "https://www.googleapis.com/auth/webmasters.readonly",
];

export const isConfigured = () =>
  Boolean(getSecret("GOOGLE_CLIENT_ID") && getSecret("GOOGLE_CLIENT_SECRET") && allowedEmails().length);

function allowedEmails() {
  return (getSecret("ADMIN_EMAILS") ?? "")
    .split(",")
    .map(email => email.trim().toLowerCase())
    .filter(Boolean);
}

const isAllowed = (email: string) => allowedEmails().includes(email.toLowerCase());

function required(name: string) {
  const value = getSecret(name);
  if (!value) throw new Error(`Missing environment variable ${name}`);
  return value;
}

// Google only accepts registered redirect addresses, so production always uses the canonical host.
const redirectUri = (url: URL) =>
  new URL("/admin/callback", import.meta.env.DEV ? url.origin : import.meta.env.SITE).href;

// Cookies are encrypted because the session holds a Google access token.
// The purpose is part of the key, so one cookie can never be replayed as the other.
const key = (purpose: string) =>
  Buffer.from(hkdfSync("sha256", required("GOOGLE_CLIENT_SECRET"), "coderystack-admin", purpose, 32));

function seal(purpose: string, value: unknown) {
  const iv = randomBytes(12);
  const cipher = createCipheriv("aes-256-gcm", key(purpose), iv);
  const body = Buffer.concat([cipher.update(JSON.stringify(value), "utf8"), cipher.final()]);
  return Buffer.concat([iv, cipher.getAuthTag(), body]).toString("base64url");
}

function unseal<T extends { expires: number }>(purpose: string, sealed?: string): T | undefined {
  if (!sealed) return;
  try {
    const data = Buffer.from(sealed, "base64url");
    const decipher = createDecipheriv("aes-256-gcm", key(purpose), data.subarray(0, 12), { authTagLength: 16 });
    decipher.setAuthTag(data.subarray(12, 28));
    const text = Buffer.concat([decipher.update(data.subarray(28)), decipher.final()]).toString("utf8");
    const value = JSON.parse(text) as T;
    return value.expires > Date.now() ? value : undefined;
  } catch {
    return;
  }
}

function setCookie(cookies: AstroCookies, name: string, value: { expires: number }) {
  cookies.set(name, seal(name, value), {
    path: "/admin",
    httpOnly: true,
    secure: !import.meta.env.DEV,
    sameSite: "lax",
    expires: new Date(value.expires),
  });
}

export function getSession(cookies: AstroCookies) {
  if (!isConfigured()) return;
  const session = unseal<Session>(SESSION_COOKIE, cookies.get(SESSION_COOKIE)?.value);
  // Checked on every request, so removing an email locks it out immediately.
  return session && isAllowed(session.email) ? session : undefined;
}

export const endSession = (cookies: AstroCookies) => cookies.delete(SESSION_COOKIE, { path: "/admin" });

export function startLogin(cookies: AstroCookies, url: URL) {
  const state = randomBytes(24).toString("base64url");
  const verifier = randomBytes(32).toString("base64url");
  setCookie(cookies, PENDING_COOKIE, { state, verifier, expires: Date.now() + 10 * 60_000 } as Pending);
  return `https://accounts.google.com/o/oauth2/v2/auth?${new URLSearchParams({
    client_id: required("GOOGLE_CLIENT_ID"),
    redirect_uri: redirectUri(url),
    response_type: "code",
    scope: SCOPES.join(" "),
    state,
    code_challenge: createHash("sha256").update(verifier).digest("base64url"),
    code_challenge_method: "S256",
    prompt: "select_account",
  })}`;
}

/** Completes the sign-in. Returns an error code for /admin?error=…, or nothing on success. */
export async function finishLogin(cookies: AstroCookies, url: URL): Promise<string | undefined> {
  const pending = unseal<Pending>(PENDING_COOKIE, cookies.get(PENDING_COOKIE)?.value);
  cookies.delete(PENDING_COOKIE, { path: "/admin" });
  const code = url.searchParams.get("code");
  if (!pending || !code || url.searchParams.get("state") !== pending.state) return "failed";

  const clientId = required("GOOGLE_CLIENT_ID");
  const response = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    body: new URLSearchParams({
      code,
      client_id: clientId,
      client_secret: required("GOOGLE_CLIENT_SECRET"),
      redirect_uri: redirectUri(url),
      grant_type: "authorization_code",
      code_verifier: pending.verifier,
    }),
  });
  if (!response.ok) {
    console.error("Admin sign-in: token exchange failed", response.status, await response.text());
    return "failed";
  }
  const tokens = await response.json();
  // The ID token comes straight from Google over TLS, so its signature needs no separate check.
  const claims = JSON.parse(Buffer.from(tokens.id_token.split(".")[1], "base64url").toString("utf8"));
  if (claims.aud !== clientId || claims.email_verified !== true || !isAllowed(claims.email)) return "denied";

  setCookie(cookies, SESSION_COOKIE, {
    email: claims.email,
    accessToken: tokens.access_token,
    expires: Date.now() + (tokens.expires_in - 60) * 1000,
  } as Session);
}
