#!/usr/bin/env python3
"""Fetch timestamped per-media snapshots. Unsupported metrics stay missing."""
import argparse
import json
import os
from datetime import datetime, timedelta, timezone

import requests

from review import ROOT, instant

API = "https://graph.instagram.com/" + os.getenv("IG_API_VERSION", "v26.0")


def get(path, **params):
    response = requests.get(f"{API}/{path}", params=params, timeout=30,
                            headers={"Authorization": "Bearer " + os.environ["IG_ACCESS_TOKEN"]})
    response.raise_for_status()
    return response.json()


def metrics(media_id, names):
    try:
        data = get(f"{media_id}/insights", metric=",".join(names))["data"]
    except requests.HTTPError as exc:
        if exc.response is None or exc.response.status_code != 400:
            raise
        if len(names) == 1:
            return {}
        mid = len(names) // 2
        return {**metrics(media_id, names[:mid]), **metrics(media_id, names[mid:])}
    result = {}
    for metric in data:
        values = metric.get("values") or []
        value = values[0].get("value") if values else metric.get("total_value", {}).get("value")
        if value is not None:
            result[metric["name"]] = value
    return result


def snapshots(days, now):
    seen, cursors, params = set(), set(), {}
    while True:
        page = get(os.environ["IG_USER_ID"] + "/media", limit=50,
                   fields="id,media_type,media_product_type,timestamp,permalink", **params)
        for media in page["data"]:
            if media["id"] in seen or instant(media["timestamp"]) < now - timedelta(days=days):
                continue
            seen.add(media["id"])
            reel = media.get("media_product_type") == "REELS"
            media["format"] = "reel" if reel else {
                "CAROUSEL_ALBUM": "carousel", "IMAGE": "post",
            }.get(media["media_type"], "other")
            names = ["reach", "saved", "shares", "views", "follows", "profile_visits"]
            if reel:
                names.append("ig_reels_avg_watch_time")
            values = metrics(media["id"], names)
            yield dict(media, insights=values, captured_at=datetime.now(timezone.utc).isoformat(),
                       unavailable=sorted(set(names) - set(values)))
        paging = page.get("paging", {})
        if not paging.get("next"):
            break
        cursor = paging.get("cursors", {}).get("after")
        if not cursor or cursor in cursors:
            raise ValueError("Invalid pagination cursor")
        cursors.add(cursor)
        params["after"] = cursor


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("days", type=int, nargs="?", default=14)
    args = parser.parse_args()
    if args.days < 1 or not all(os.getenv(k) for k in ("IG_ACCESS_TOKEN", "IG_USER_ID")):
        parser.error("Provide positive days, IG_USER_ID and IG_ACCESS_TOKEN")
    now = datetime.now(timezone.utc)
    target = ROOT / "insights/raw" / f"{now:%Y%m%dT%H%M%S%fZ}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = list(snapshots(args.days, now))
    except (requests.RequestException, ValueError, KeyError) as exc:
        raise SystemExit(f"Insights fetch failed ({type(exc).__name__}). Check API access and version.")
    target.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    print(f"{len(data)} posts → {target}. Inspect unavailable fields before drawing conclusions.")
    if data and not any("reach" in r["insights"] for r in data):
        raise SystemExit("No reach returned. Check permissions or use manual snapshots.")
