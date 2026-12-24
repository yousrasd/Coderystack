import { absoluteUrl, blogDescription, getPublishedPosts } from "@/utils/blog";

export const prerender = true;

export async function GET() {
  const posts = await getPublishedPosts();
  const links = posts.map(({ id, data }) =>
    `- [${data.title}](${absoluteUrl(`/posts/${id}`)}) — ${data.description}`
  );
  return new Response(`# CoderyStack

> ${blogDescription}

## About

- [Yousra Saidani](${absoluteUrl("/about")})
- [Portfolio and Fisky](${absoluteUrl("/#projects")})

## Blog

${links.join("\n")}
`, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
}
