import { getSecret } from "astro:env/server";

export type Range = { start: string; end: string };
type Row = { dimensionValues?: { value: string }[]; metricValues: { value: string }[] };
type Report = { rows?: Row[]; rowCount?: number; metadata?: { timeZone?: string } };
type SearchRow = { keys?: string[]; clicks: number; impressions: number; ctr: number; position: number };

const DAY = 86_400_000;
const iso = (time: number) => new Date(time).toISOString().slice(0, 10);

/** The last `days` full days ending `lag` days ago, plus the equal period before it. */
export function periods(days: number, lag: number): { current: Range; previous: Range } {
  const end = Date.now() - lag * DAY;
  return {
    current: { start: iso(end - (days - 1) * DAY), end: iso(end) },
    previous: { start: iso(end - (2 * days - 1) * DAY), end: iso(end - days * DAY) },
  };
}

function datesIn({ start, end }: Range) {
  const dates: string[] = [];
  for (let time = Date.parse(start); time <= Date.parse(end); time += DAY) dates.push(iso(time));
  return dates;
}

async function call<T>(token: string, url: string, body?: unknown): Promise<T> {
  const response = await fetch(url, {
    method: body ? "POST" : "GET",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
    signal: AbortSignal.timeout(20_000),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error?.message ?? `Google answered with status ${response.status}`);
  return data;
}

const names = (values: string[]) => values.map(name => ({ name }));
const numbers = (row?: Row) => row?.metricValues.map(({ value }) => Number(value)) ?? [];
const label = (value: string) => (value === "(not set)" || !value ? "Unknown" : value);

const DEVICES: Record<string, string> = { mobile: "Phone", desktop: "Desktop", tablet: "Tablet", "smart tv": "TV" };
const device = (category: string) => DEVICES[category] ?? label(category);
const known = (value: string) => Boolean(value) && value !== "(not set)" && value !== "(other)";
const place = (city: string, country: string) => [city, country].filter(known).join(", ") || "Unknown";

function propertyUrl() {
  const property = getSecret("GA_PROPERTY_ID");
  if (!property) throw new Error("GA_PROPERTY_ID is not set.");
  return `https://analyticsdata.googleapis.com/v1beta/properties/${encodeURIComponent(property)}`;
}

/** Everyone active in the last 30 minutes, newest first. Google allows at most four dimensions here. */
export async function getLive(token: string) {
  const report = await call<Report>(token, `${propertyUrl()}:runRealtimeReport`, {
    dimensions: names(["minutesAgo", "deviceCategory", "city", "country"]),
    metrics: names(["activeUsers"]),
    orderBys: [{ dimension: { dimensionName: "minutesAgo" } }],
    limit: 500,
  });
  return (report.rows ?? []).map(row => {
    const [ago, category, city, country] = row.dimensionValues!.map(({ value }) => value);
    return { ago: Number(ago), device: device(category), place: place(city, country), visitors: numbers(row)[0] };
  });
}

const origin = (source: string, medium: string) => {
  if (source === "(direct)") return "Direct";
  if (!known(source)) return "Unknown";
  return medium === "organic" ? `${source[0].toUpperCase()}${source.slice(1)} search` : source;
};

/**
 * The searches that got clicks on one day, by page and device. Google never says which visitor made a search,
 * so these can only suggest what brought someone to a page.
 */
async function searchesOn(token: string, date: string) {
  const site = await findSite(token);
  const { rows = [] } = await call<{ rows?: SearchRow[] }>(token, `${SEARCH_API}/${encodeURIComponent(site)}/searchAnalytics/query`, {
    startDate: date, endDate: date, dimensions: ["page", "device", "query"], dataState: "all", rowLimit: 5000,
  });
  const found = new Map<string, string[]>();
  for (const { keys, clicks } of rows) {
    if (!clicks) continue;
    const [page, category, query] = keys!;
    const key = visitKey(new URL(page).pathname, category);
    found.set(key, [...(found.get(key) ?? []), query]);
  }
  return found;
}
const visitKey = (path: string, category: string) => `${category.toLowerCase()} ${path.replace(/(.)\/$/, "$1")}`;

/** One day of visits by minute, newest first. Without a date it reads today in the property's time zone. */
export async function getDay(token: string, date?: string) {
  const day = date ?? "today";
  const limit = 2000;
  const dateRanges = [{ startDate: day, endDate: day }];
  const report = call<{ reports: Report[] }>(token, `${propertyUrl()}:batchRunReports`, {
    requests: [
      {
        dateRanges,
        dimensions: names([
          "dateHourMinute", "deviceCategory", "mobileDeviceMarketingName", "operatingSystem", "city", "country", "pagePath",
          "sessionSourceMedium",
        ]),
        metrics: names(["activeUsers", "screenPageViews"]),
        orderBys: [{ dimension: { dimensionName: "dateHourMinute" }, desc: true }],
        limit,
      },
      {
        dateRanges,
        dimensions: names(["deviceCategory"]),
        metrics: names(["activeUsers"]),
        orderBys: [{ metric: { metricName: "activeUsers" }, desc: true }],
      },
    ],
  });
  // Search Console counts days in Pacific time. The log is still useful without it.
  const searchDay = date ?? new Date().toLocaleDateString("en-CA", { timeZone: "America/Los_Angeles" });
  const [{ reports: [log, devices] }, searches] = await Promise.all([
    report,
    searchesOn(token, searchDay).catch(() => new Map<string, string[]>()),
  ]);
  const timeZone = log.metadata?.timeZone ?? "UTC";
  // The en-CA locale writes dates as YYYY-MM-DD.
  const today = new Date().toLocaleDateString("en-CA", { timeZone });
  return {
    date: date ?? today,
    today,
    timeZone,
    cut: (log.rowCount ?? 0) > limit ? limit : 0,
    devices: (devices.rows ?? []).map(row => ({ name: device(row.dimensionValues![0].value), visitors: numbers(row)[0] })),
    visits: (log.rows ?? []).map(row => {
      const [time, category, model, system, city, country, page, cameFrom] = row.dimensionValues!.map(({ value }) => value);
      const [source, medium] = cameFrom.split(" / ");
      const [visitors, views] = numbers(row);
      const details = [category === "desktop" ? "" : model, system].filter(known).join(", ");
      return {
        time: `${time.slice(8, 10)}:${time.slice(10, 12)}`,
        device: details ? `${device(category)} (${details})` : device(category),
        place: place(city, country),
        page: label(page),
        from: origin(source, medium),
        searches: source === "google" && medium === "organic" ? (searches.get(visitKey(page, category)) ?? []).slice(0, 3) : [],
        visitors,
        views,
      };
    }),
  };
}

export async function getAnalytics(token: string, days: number) {
  const base = propertyUrl();
  const { current, previous } = periods(days, 1);
  const range = ({ start, end }: Range) => ({ startDate: start, endDate: end });
  const top = (dimension: string, metrics: string[], limit: number) => ({
    dateRanges: [range(current)],
    dimensions: names([dimension]),
    metrics: names(metrics),
    orderBys: [{ metric: { metricName: metrics[0] }, desc: true }],
    limit,
  });
  const totals = (period: Range) => ({
    dateRanges: [range(period)],
    metrics: names(["activeUsers", "sessions", "screenPageViews", "averageSessionDuration"]),
  });
  const batch = (requests: unknown[]) =>
    call<{ reports: Report[] }>(token, `${base}:batchRunReports`, { requests });

  const [first, second, live] = await Promise.all([
    batch([
      totals(current),
      totals(previous),
      {
        dateRanges: [range(current)],
        dimensions: names(["date"]),
        metrics: names(["activeUsers", "sessions", "screenPageViews"]),
        limit: 1000,
      },
      top("country", ["activeUsers", "sessions"], 250),
      top("pagePath", ["screenPageViews", "activeUsers"], 100),
    ]),
    batch([top("sessionSource", ["sessions", "activeUsers"], 100), top("deviceCategory", ["activeUsers", "sessions"], 10)]),
    call<Report>(token, `${base}:runRealtimeReport`, { metrics: names(["activeUsers"]) }),
  ]);

  const total = (report: Report) => {
    const [visitors = 0, sessions = 0, views = 0, duration = 0] = numbers(report.rows?.[0]);
    return { visitors, sessions, views, duration };
  };
  const list = (report: Report) =>
    (report.rows ?? []).map(row => {
      const [value = 0, other = 0] = numbers(row);
      return { name: label(row.dimensionValues![0].value), value, other };
    });
  const [now, before, daily, countries, pages] = first.reports;
  const [sources, devices] = second.reports;
  // Analytics leaves out days without visits; the chart needs them as zeros.
  const byDate = new Map((daily.rows ?? []).map(row => [row.dimensionValues![0].value, numbers(row)]));

  return {
    range: current,
    active: numbers(live.rows?.[0])[0] ?? 0,
    current: total(now),
    previous: total(before),
    daily: datesIn(current).map(date => {
      const [visitors = 0, sessions = 0, views = 0] = byDate.get(date.replaceAll("-", "")) ?? [];
      return { date, visitors, sessions, views };
    }),
    countries: list(countries),
    pages: list(pages),
    sources: list(sources),
    devices: list(devices).map(row => ({ ...row, name: device(row.name) })),
  };
}

const SEARCH_API = "https://www.googleapis.com/webmasters/v3/sites";

async function findSite(token: string) {
  const { siteEntry = [] } = await call<{ siteEntry?: { siteUrl: string; permissionLevel: string }[] }>(token, SEARCH_API);
  const verified = siteEntry.filter(site => site.permissionLevel !== "siteUnverifiedUser").map(site => site.siteUrl);
  const site = ["sc-domain:coderystack.com", "https://www.coderystack.com/"].find(url => verified.includes(url));
  if (!site) throw new Error("This Google account has no access to coderystack.com in Search Console.");
  return site;
}

export async function getSearch(token: string, days: number) {
  const site = await findSite(token);

  // Search Console needs two to three days to finalise its numbers.
  const { current, previous } = periods(days, 3);
  const query = async (period: Range, dimensions: string[]) => {
    const body = { startDate: period.start, endDate: period.end, dimensions, rowLimit: 5000 };
    const { rows = [] } = await call<{ rows?: SearchRow[] }>(
      token, `${SEARCH_API}/${encodeURIComponent(site)}/searchAnalytics/query`, body,
    );
    return rows;
  };
  const [now, before, queries, landings] = await Promise.all([
    query(current, []),
    query(previous, []),
    query(current, ["query"]),
    query(current, ["query", "page"]),
  ]);

  const pageFor = new Map<string, SearchRow>();
  for (const row of landings) {
    const best = pageFor.get(row.keys![0]);
    if (!best || row.clicks > best.clicks || (row.clicks === best.clicks && row.impressions > best.impressions)) {
      pageFor.set(row.keys![0], row);
    }
  }
  const none = { clicks: 0, impressions: 0, ctr: 0, position: 0 };
  return {
    range: current,
    current: now[0] ?? none,
    previous: before[0] ?? none,
    keywordClicks: queries.reduce((sum, row) => sum + row.clicks, 0),
    keywords: queries
      .map(({ keys, clicks, impressions, ctr, position }) => ({
        query: keys![0], clicks, impressions, ctr, position, page: pageFor.get(keys![0])?.keys![1],
      }))
      .sort((a, b) => b.clicks - a.clicks || b.impressions - a.impressions),
  };
}
