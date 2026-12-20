#!/usr/bin/env python3
"""Read-only seven-day scorecard from local snapshots. No Instagram credentials needed."""
import csv
import json
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

ROOT = Path(__file__).resolve().parents[1] / "content"
COUNTS = ("reach", "follows", "saved", "shares", "nonfollower_reach")
FIELDS = ("format", "pillar", "language_lead", "hook_family", "distribution", "experiment")


def instant(value):
    if not isinstance(value, datetime):
        value = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("timestamps need a UTC offset")
    return value.astimezone(timezone.utc)


def count(value):
    if value in ("", None):
        return None
    if not str(value).isdigit():
        raise ValueError(f"expected a nonnegative integer, got {value!r}")
    return int(value)


def load_rows(path):
    if path.suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not {"id", "timestamp", "captured_at"} <= set(reader.fieldnames or []):
                raise ValueError("map CSV headers to playbook/insights-template.csv")
            yield from reader
    else:
        for media in json.loads(path.read_text()):
            yield {**media, **media.get("insights", {})}


def collect(root, now):
    meta, notes = {}, []
    for path in sorted((root / "published").glob("*/post.yaml")):
        spec = yaml.safe_load(path.read_text())
        if spec.get("published_id"):
            key = str(spec["published_id"])
            if key in meta:
                raise ValueError(f"duplicate published_id {key}")
            meta[key] = spec
    candidates = defaultdict(list)
    for path in sorted((root / "insights/raw").glob("*")):
        if path.suffix not in {".csv", ".json"}:
            continue
        for index, item in enumerate(load_rows(path), 1):
            try:
                key = str(item.get("id") or "").strip()
                if not key:
                    raise ValueError("missing media ID")
                published = instant(item["timestamp"])
                captured = instant(item["captured_at"])
                age = (captured - published).total_seconds() / 3600
                if captured > now or published > now:
                    raise ValueError("future timestamp")
                if age < 0:
                    raise ValueError("capture predates publication")
                info = meta.get(key, {})
                row = {k: item.get(k) or info.get(k) or "?" for k in FIELDS}
                if info.get("trial_reel") or item.get("trial_reel") is True:
                    row["distribution"] = "trial"
                row.update({k: count(item.get(k)) for k in COUNTS})
                if row["nonfollower_reach"] is not None and row["reach"] is not None and row["nonfollower_reach"] > row["reach"]:
                    raise ValueError("non-follower reach exceeds reach")
                row.update(id=key, published=published, age=age, captured=captured)
                if item.get("insights_error") or item.get("unavailable"):
                    notes.append(f"{key} has incomplete API data. Check the app.")
                candidates[key].append(row)
            except (ValueError, KeyError, TypeError) as exc:
                notes.append(f"{path.name} row {index} skipped ({exc})")
    for key in sorted(meta.keys() - candidates.keys()):
        notes.append(f"{key} has no recorded snapshot.")
    selected = []
    for key, rows in candidates.items():
        if len({r["published"] for r in rows}) != 1:
            notes.append(f"{key} has conflicting publication times. Check its ID.")
            continue
        valid = [r for r in rows if 144 <= r["age"] <= 192 and r["reach"]]
        if not valid:
            due = rows[0]["published"].astimezone(ZoneInfo("America/Toronto"))
            notes.append(f"{key} needs a snapshot with positive reach at age 6–8 days (posted {due:%Y-%m-%d %H:%M} Toronto).")
            continue
        # Keep a single observation, never add repeated lifetime totals.
        best = min(valid, key=lambda r: (abs(r["age"] - 168), -sum(r[c] is not None for c in COUNTS)))
        selected.append(best)
    return sorted(selected, key=lambda r: r["published"]), notes


def rate(row, key):
    return 1000 * row[key] / row["reach"] if row["reach"] and row[key] is not None else None


def display(value):
    return "—" if value is None else f"{value:.2f}" if isinstance(value, float) else str(value)


def report(root=ROOT, now=None):
    now = now or datetime.now(timezone.utc)
    rows, notes = collect(root, now)
    output = ["# Seven-day post scorecard", "", "Rates per 1,000 accounts reached. — means unavailable.",
              "", "| Published (Toronto) | ID | Age h | Distribution | Format | Pillar | Lang | Hook | Test | Reach | Non-followers | Follows | Follows/1k | Saves/1k | Shares/1k |",
              "|" + "---|" * 15]
    groups = defaultdict(list)
    for row in rows:
        cells = [row["published"].astimezone(ZoneInfo("America/Toronto")).date(), row["id"],
                 round(row["age"]), row["distribution"], row["format"], row["pillar"], row["language_lead"],
                 row["hook_family"], row["experiment"], row["reach"], row["nonfollower_reach"], row["follows"],
                 *(rate(row, k) for k in ("follows", "saved", "shares"))]
        output.append("| " + " | ".join(display(x).replace("|", "/") for x in cells) + " |")
        if row["distribution"] == "organic" and row["format"] in {"post", "carousel", "reel"}:
            groups[row["format"]].append(row)
    if not rows:
        output.append("\nBaseline pending. No comparable snapshots yet.")
    output.extend(["", "## Organic baseline by format", ""])
    for fmt, group in sorted(groups.items()):
        recent = group[-8:]
        output.append(f"- {fmt}, last {len(recent)} eligible posts")
        for field in ("follows", "saved", "shares"):
            rates = [rate(r, field) for r in recent if r[field] is not None]
            med = statistics.median(rates) if rates else None
            flag = " (insufficient data)" if len(rates) < 4 else ""
            output.append(f"  - {field}/1k median {display(med)}, n={len(rates)}{flag}")
    output.extend(["", "## Measurement gaps", ""] + ["- " + n for n in dict.fromkeys(notes)])
    if not notes:
        output.append("No flagged imports." if rows else "Record the first post using playbook/insights-template.csv.")
    return "\n".join(output)


if __name__ == "__main__":
    try:
        print(report())
    except (ValueError, OSError, yaml.YAMLError) as error:
        sys.exit(f"Cannot build scorecard. {error}")
