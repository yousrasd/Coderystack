import { defineCollection } from "astro:content";
import { z } from "astro/zod";
import { glob } from "astro/loaders";

const postCollection = defineCollection({
  loader: glob({ pattern: "**/*.{md,mdx}", base: "./src/content/posts" }),
  schema: z.object({
    id: z.string().optional(),
    title: z.string(),
    meta_title: z.string().optional(),
    description: z.string().min(1),
    date: z.date(),
    updated: z.date().optional(),
    resources: z.array(z.object({ title: z.string(), url: z.url({ protocol: /^https?$/ }) })).optional(),
    image: z.string().optional(),
    authors: z.array(z.string()).default(["admin"]),
    categories: z.array(z.string()).default(["others"]),
    tags: z.array(z.string()).default(["others"]),
    draft: z.boolean().optional(),
    embededCodeLanguage: z.string().optional(),
  }),
});

export const collections = {
  posts: postCollection,
};
