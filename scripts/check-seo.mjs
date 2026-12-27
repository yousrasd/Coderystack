import assert from "node:assert/strict";
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { load } from "cheerio";
import sharp from "sharp";

const root = ".vercel/output/static";
const origin = "https://www.coderystack.com";
const read = path => readFileSync(root + path, "utf8");
const html = path => load(read(path === "/" ? "/index.html" : path + "/index.html"));
const xml = path => load(read(path), { xml: true });
const values = nodes => nodes.toArray().map(node => node.children[0].data);
const map = xml("/sitemap.xml");
const feed = xml("/rss.xml");
const urls = values(map("urlset > url > loc"));
const blog = html("/blog");
const posts = blog("main .post-link").toArray().map(a => origin + a.attribs.href);
const index = read("/llms.txt");

assert.ok(posts.length > 0);
assert.equal(new Set(urls).size, urls.length);
assert.ok(read("/robots.txt").includes(`Sitemap: ${origin}/sitemap.xml`));
// Vercel selects these static files by hostname before the Astro routes run.
const agency = "https://agency.coderystack.com";
const { routes } = JSON.parse(readFileSync("vercel.json", "utf8"));
for (const [source, target] of [
  ["/posts", "/blog"],
  ["/posts/post6-forced-to-code-without-ai", "/posts/post6-forced-to-code-without-ai-for-2-hours-what-i-learnt"],
]) {
  for (const path of [source, source + "/"]) {
    const route = routes.find(r => new RegExp(r.src).test(path));
    assert.equal(route?.status, 301, path);
    assert.deepEqual(route.has, [{ type: "host", value: new URL(origin).hostname }]);
    assert.equal(route.headers.Location, target);
    assert.ok(!urls.includes(origin + path), path);
  }
  assert.ok(urls.includes(origin + target), target);
}
for (const route of routes.filter(r => r.status === 301)) {
  for (const url of urls) assert.doesNotMatch(new URL(url).pathname, new RegExp(route.src), url);
}
for (const file of ["robots.txt", "sitemap.xml"]) {
  const route = routes.find(r => r.dest === "/agency/" + file);
  assert.ok(route, `Missing agency route for ${file}`);
  assert.deepEqual(route.has, [{ type: "host", value: new URL(agency).hostname }]);
  assert.match("/" + file, new RegExp(route.src));
}
assert.equal(read("/agency/robots.txt").trim(), `Sitemap: ${agency}/sitemap.xml`);
const agencyMap = xml("/agency/sitemap.xml");
const agencyHome = load(read("/agency/landing.html"));
assert.deepEqual(values(agencyMap("urlset > url > loc")), [agency + "/"]);
assert.equal(agencyHome('link[rel="canonical"]').attr("href"), agency + "/");
for (const page of [html("/"), agencyHome]) {
  const icon = page('head link[rel="icon"][type="image/png"][sizes="192x192"]');
  assert.equal(icon.attr("href"), "/favicon.png");
}
const favicon = sharp(root + "/favicon.png");
const iconInfo = await favicon.metadata();
assert.deepEqual([iconInfo.format, iconInfo.width, iconInfo.height], ["png", 192, 192]);
// Compare decoded pixels so a stale favicon cannot silently survive a rebrand.
const mark = sharp(root + "/brand/mark-light.svg", { density: 288 }).resize(192, 192);
const pixels = await favicon.ensureAlpha().raw().toBuffer();
const expected = await mark.ensureAlpha().raw().toBuffer();
const difference = pixels.reduce((sum, value, i) => sum + Math.abs(value - expected[i]), 0);
assert.ok(difference / pixels.length < 2, "Favicon differs from brand mark");
assert.deepEqual(urls.filter(url => url.startsWith(origin + "/posts/")), posts);
assert.deepEqual(values(feed("channel > item > guid")), posts);
assert.deepEqual(readdirSync(root + "/posts").map(id => origin + "/posts/" + id).sort(), [...posts].sort());
assert.match(load(read("/404.html"))('meta[name="robots"]').attr("content"), /noindex/);

const titles = new Set();
const descriptions = new Set();
for (const url of urls) {
  const { pathname, origin: host } = new URL(url);
  assert.equal(host, origin);
  const $ = html(pathname);
  const meta = key => $(`meta[name="${key}"], meta[property="${key}"]`).attr("content");
  const title = $("head title").text();
  const description = meta("description");
  assert.ok(title && !titles.has(title), url);
  assert.ok(description && !descriptions.has(description), url);
  titles.add(title);
  descriptions.add(description);
  assert.equal($("main h1").length, 1, url);
  assert.equal($('link[rel="canonical"]').length, 1, url);
  assert.equal($('link[rel="canonical"]').attr("href"), url);
  assert.equal($('link[type="application/rss+xml"]').attr("href"), origin + "/rss.xml");
  assert.doesNotMatch(meta("robots"), /noindex/);
  assert.equal(meta("og:url"), url);
  assert.equal(meta("og:description"), description);
  assert.equal(meta("twitter:image"), meta("og:image"));
  const image = new URL(meta("og:image"));
  assert.equal(image.origin, origin);
  const { width, height } = await sharp(root + image.pathname).metadata();
  assert.deepEqual([width, height], [1200, 630]);
  const graph = JSON.parse($('head script[type="application/ld+json"]').text())["@graph"];
  const entity = type => graph.find(node => node["@type"] === type);
  if (pathname === "/blog") assert.deepEqual(entity("Blog").blogPost.map(p => p.url), posts);
  if (!posts.includes(url)) continue;
  assert.ok(index.includes(`](${url})`), url);
  const article = entity("BlogPosting");
  assert.equal(article.url, url);
  assert.equal(article.headline, $("article h1").text());
  assert.equal(article.description, description);
  assert.equal(article.datePublished, $("article time").first().attr("datetime"));
  assert.equal(entity("Person").name, $('article [rel="author"]').text());
  assert.equal(article.author["@id"], entity("Person")["@id"]);
  assert.equal(entity("BreadcrumbList").itemListElement.at(-1).item, url);
  assert.ok($("article .markdown").text().trim(), url);
  $("article details a").each((_, a) => {
    const id = a.attribs.href.slice(1);
    assert.equal($(`article h2[id="${id}"]`).length, 1, url + "#" + id);
  });
  $('main a[href^="/"], article img[src^="/"]').each((_, el) => {
    const path = el.attribs.href ?? el.attribs.src;
    assert.ok(existsSync(root + path.split("#")[0]), `${url} links to missing ${path}`);
  });
}
console.log(`Checked ${urls.length} canonical pages and ${posts.length} articles, including feeds, metadata, links and social images.`);
