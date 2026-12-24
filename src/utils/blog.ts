import { getCollection, type CollectionEntry } from "astro:content";

export type Post = CollectionEntry<"posts">;
export const author = "Yousra Saidani";
export const blogTitle = "Kotlin, backend engineering and AI";
export const blogDescription = "Kotlin tutorials, AI concepts and practical lessons from building Fisky, a receipt organizer for iOS and Android, by Yousra Saidani.";

export function absoluteUrl(path: string) {
  return new URL(path, import.meta.env.SITE).href;
}

export function topics(post: Post) {
  return [...new Set([...post.data.categories, ...post.data.tags])].filter(t => t !== "others");
}

export async function getPublishedPosts() {
  const now = Date.now();
  const posts = await getCollection("posts", ({ id, data }) =>
    !id.startsWith("-") && !data.draft && data.date.getTime() <= now
  );
  return posts.sort((a, b) =>
    b.data.date.getTime() - a.data.date.getTime() ||
    b.id.localeCompare(a.id, "en", { numeric: true })
  );
}

export function relatedPosts(post: Post, posts: Post[]) {
  const current = new Set(topics(post));
  return posts.filter(other => post.id !== other.id)
    .map(other => ({ other, overlap: topics(other).filter(t => current.has(t)).length }))
    .filter(({ overlap }) => overlap > 0)
    .sort((a, b) => b.overlap - a.overlap)
    .slice(0, 2)
    .map(({ other }) => other);
}
