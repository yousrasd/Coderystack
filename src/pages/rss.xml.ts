import { getPublishedPosts, absoluteUrl, blogDescription } from "@/utils/blog";
import { escapeXml, xmlResponse } from "@/utils/xml";

export const prerender = true;

export async function GET() {
  const posts = await getPublishedPosts();
  const items = posts.map(({ id, data }) => {
    const url = escapeXml(absoluteUrl(`/posts/${id}`));
    return `<item>
      <title>${escapeXml(data.title)}</title>
      <description>${escapeXml(data.description)}</description>
      <pubDate>${data.date.toUTCString()}</pubDate>
      <link>${url}</link>
      <guid isPermaLink="true">${url}</guid>
    </item>`;
  });
  return xmlResponse(`<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>CoderyStack Blog</title>
    <link>${absoluteUrl("/blog")}</link>
    <atom:link href="${absoluteUrl("/rss.xml")}" rel="self" type="application/rss+xml" />
    <description>${escapeXml(blogDescription)}</description>
    <language>en</language>
    ${items.join("\n    ")}
  </channel>
</rss>`, "application/rss+xml");
}
