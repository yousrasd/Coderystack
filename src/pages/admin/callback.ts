import type { APIRoute } from "astro";
import { finishLogin, isConfigured } from "@/utils/admin/auth";

export const GET: APIRoute = async ({ cookies, url, redirect }) => {
  if (!isConfigured()) return redirect("/admin");
  const error = await finishLogin(cookies, url);
  return redirect(error ? `/admin?error=${error}` : "/admin");
};
