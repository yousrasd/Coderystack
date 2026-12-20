#!/usr/bin/env python3
"""Human-invoked publishing for approved organic JPEG carousels and standard Reels."""
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
import yaml

from check_post import check

API = "https://graph.instagram.com/" + os.getenv("IG_API_VERSION", "v26.0")
ROOT = Path(__file__).resolve().parents[1] / "content"


def request(method, path, **kwargs):
    response = requests.request(method, f"{API}/{path}", timeout=60,
                                headers={"Authorization": "Bearer " + os.environ["IG_ACCESS_TOKEN"]}, **kwargs)
    if not response.ok:
        raise ValueError(f"Instagram HTTP {response.status_code} on {path}. Verify permissions and media.")
    return response.json()


def wait_ready(container):
    for _ in range(40):
        status = request("GET", container, params={"fields": "status_code"})["status_code"]
        if status == "FINISHED":
            return
        if status in {"ERROR", "EXPIRED", "PUBLISHED"}:
            raise ValueError(f"Container status {status}. Check Instagram.")
        time.sleep(5)
    raise ValueError("Container not ready. Check Instagram.")


def main(folder):
    folder = Path(folder).resolve()
    spec = check(folder, publishing=True)
    if folder.parent != (ROOT / "queue").resolve():
        raise ValueError("Publish only from content/queue/")
    dest = ROOT / "published" / folder.name
    if dest.exists():
        raise ValueError("Published folder already exists")
    dest.parent.mkdir(parents=True, exist_ok=True)
    user = os.getenv("IG_USER_ID")
    if not user or not os.getenv("IG_ACCESS_TOKEN"):
        raise ValueError("Set IG_USER_ID and IG_ACCESS_TOKEN")
    urls = spec.get("media_urls")
    if not urls and os.getenv("MEDIA_BASE_URL"):
        base = os.environ["MEDIA_BASE_URL"].rstrip("/")
        urls = [f"{base}/{folder.name}/{Path(name).name}" for name in spec["media"]]
    if not isinstance(urls, list) or len(urls) != len(spec["media"]) or len(set(urls)) != len(urls):
        raise ValueError("Provide one distinct public URL per approved file in order")
    for url in urls + ([spec["cover_url"]] if spec.get("cover_url") else []):
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ValueError("Expected HTTPS media URLs")

    def create(**params):
        container = request("POST", f"{user}/media", data=params)["id"]
        wait_ready(container)
        return container

    if spec["format"] == "carousel":
        children = [create(image_url=url, is_carousel_item="true", alt_text=alt)
                    for url, alt in zip(urls, spec["alt_text"])]
        container = create(media_type="CAROUSEL", children=",".join(children), caption=spec["caption"])
    else:
        params = {"media_type": "REELS", "video_url": urls[0], "caption": spec["caption"], "share_to_feed": "true"}
        if spec.get("cover_url"):
            params["cover_url"] = spec["cover_url"]
        container = create(**params)
    # Leave a durable marker on timeout, crash or ambiguous response. Do not auto-retry.
    with (folder / ".publishing").open("x") as marker:
        marker.write(f"Check Instagram before retrying. Container {container}\n")
    media = request("POST", f"{user}/media_publish", data={"creation_id": container})
    spec.update(published_id=str(media["id"]), published_at=datetime.now(timezone.utc).isoformat())
    temp = folder / ".published.yaml"
    temp.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False))
    temp.replace(folder / "post.yaml")
    (folder / ".publishing").unlink()
    shutil.move(str(folder), str(dest))
    print(f"Published {media['id']}. Archived in {dest}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/publish.py <approved-folder>")
    try:
        main(sys.argv[1])
    except (ValueError, OSError, KeyError, yaml.YAMLError, requests.RequestException) as exc:
        detail = type(exc).__name__ if isinstance(exc, requests.RequestException) else str(exc)
        sys.exit(f"Stopped. {detail} Check Instagram before retrying.")
