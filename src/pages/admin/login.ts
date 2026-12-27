import type { APIRoute } from "astro";
import { isConfigured, startLogin } from "@/utils/admin/auth";

export const GET: APIRoute = ({ cookies, url, redirect }) =>
  redirect(isConfigured() ? startLogin(cookies, url) : "/admin");
