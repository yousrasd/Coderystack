import { getPublishedPosts, absoluteUrl } from "@/utils/blog";
import { escapeXml, xmlResponse } from "@/utils/xml";

export const prerender = true;

export async function GET() {
  const posts = await getPublishedPosts();
  const entry = (path: string, modified?: Date) =>
    `<url><loc>${escapeXml(absoluteUrl(path))}</loc>${modified ? `<lastmod>${modified.toISOString()}</lastmod>` : ""}</url>`;
  const urls = [
    ...["/", "/about", "/blog", "/contact"].map(path => entry(path)),
    ...posts.map(({ id, data }) => entry(`/posts/${id}`, data.updated ?? data.date)),
  ];
  return xmlResponse(`<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  ${urls.join("\n  ")}
</urlset>`);
}
