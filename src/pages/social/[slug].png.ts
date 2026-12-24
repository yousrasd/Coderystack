import { resolve } from "node:path";
import sharp from "sharp";
import { author, blogTitle, getPublishedPosts } from "@/utils/blog";
import { escapeXml } from "@/utils/xml";

export const prerender = true;

export async function getStaticPaths() {
  const posts = await getPublishedPosts();
  return [
    { params: { slug: "site" }, props: { title: author, subtitle: "Mobile and backend engineer  ·  Creator of Fisky" } },
    { params: { slug: "blog" }, props: { title: blogTitle, subtitle: `Engineering notes by ${author}` } },
    ...posts.map(({ id, data }) => ({
      params: { slug: id }, props: { title: data.title, subtitle: `${author}  ·  CoderyStack Blog` },
    })),
  ];
}

function lettering(value: string, size: number, bold = true) {
  return sharp({ text: {
    text: `<span foreground="${bold ? "#0b2521" : "#405b54"}">${escapeXml(value)}</span>`,
    fontfile: resolve("public/fonts/dm-sans.ttf"),
    font: `DM Sans ${bold ? "Bold" : "Regular"} ${size}`,
    width: 1040, wrap: "word-char", rgba: true,
  } }).png().toBuffer({ resolveWithObject: true });
}

export async function GET({ props }: { props: { title: string; subtitle: string } }) {
  let size = 80;
  let title = await lettering(props.title, size);
  while (title.info.height > 310 && size > 32) {
    size -= 4;
    title = await lettering(props.title, size);
  }
  const subtitle = await lettering(props.subtitle, 31, false);
  const logo = await sharp("public/brand/coderystack-light.svg").resize(300).png().toBuffer();
  const background = Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630">
    <rect width="1200" height="630" fill="#fafcf9"/>
    <circle cx="1150" cy="-55" r="208" fill="#d5f5e8"/>
    <circle cx="973" cy="76" r="34" fill="#f6c9d6"/>
    <path d="M80 492H1120" stroke="#c5ddd3" stroke-width="2"/>
  </svg>`);
  const png = await sharp(background).composite([
    { input: logo, left: 78, top: 62 },
    { input: title.data, left: 80, top: Math.round(310 - title.info.height / 2) },
    { input: subtitle.data, left: 80, top: 536 },
  ]).png().toBuffer();
  return new Response(new Uint8Array(png), { headers: { "Content-Type": "image/png" } });
}
