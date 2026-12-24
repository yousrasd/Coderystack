import { absoluteUrl } from "@/utils/blog";

export const prerender = true;

// Cloudflare provides the managed crawler rules in production.
export function GET() {
  return new Response(`Sitemap: ${absoluteUrl("/sitemap.xml")}\n`, {
    headers: { "Content-Type": "text/plain; charset=utf-8" },
  });
}
