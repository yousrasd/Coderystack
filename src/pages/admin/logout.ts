import type { APIRoute } from "astro";
import { endSession } from "@/utils/admin/auth";

export const POST: APIRoute = ({ cookies, redirect }) => {
  endSession(cookies);
  return redirect("/admin", 303);
};
