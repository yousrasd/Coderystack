#!/usr/bin/env python3
"""Local post checks. Does not approve, publish or use the network."""
import sys
from pathlib import Path
from urllib.parse import urlparse

import yaml

import brand


def check(folder, *, publishing=False):
    folder = Path(folder).resolve()
    spec = yaml.safe_load((folder / "post.yaml").read_text())
    if not isinstance(spec, dict):
        raise ValueError("Expected a post manifest")
    if spec.get("published_id") or (folder / ".publishing").exists():
        raise ValueError("Already published or pending confirmation. Check Instagram before any retry.")
    if spec.get("verdict") != "READY" or type(spec.get("approved")) is not bool:
        raise ValueError("A READY verdict and explicit boolean approval field are required")
    if publishing and spec["approved"] is not True:
        raise ValueError("Only Yousra can set approved: true")
    for name, choices in {
        "format": ("reel", "carousel", "post"), "language_lead": ("en", "fr"),
        "pillar": ("MOBILE_AI", "WORKFLOW", "BUILD_LOG", "TOOLKIT"),
        "audience": ("builders", "founders", "both"), "distribution": ("organic", "trial", "paid", "collab"),
        "hook_family": tuple(f"H{i}" for i in range(1, 9)),
        "primary_metric": ("follows_per_1000", "shares_per_1000", "saves_per_1000"),
        "cta": ("follow", "question", "resource", "save", "keyword")
    }.items():
        if spec.get(name) not in choices:
            raise ValueError(f"Check {name}. Choose from {choices}")
    for key in ("slug", "proof", "ai_concept", "mobile_angle", "limitation", "experiment", "caption"):
        if not isinstance(spec.get(key), str) or not spec[key].strip():
            raise ValueError(f"Missing {key}")
    if len(spec["caption"]) > 2200 or any(t in spec["caption"] for t in ("{{", "[TODO", "—", ";")):
        raise ValueError("Check caption length, placeholders and punctuation")
    for key in ("trial_reel", "is_ai_generated"):
        if type(spec.get(key)) is not bool:
            raise ValueError(f"Explicit boolean required for {key}")
    if spec["trial_reel"] != (spec["distribution"] == "trial") or (spec["trial_reel"] and spec["format"] != "reel"):
        raise ValueError("Check trial and distribution flags")
    if publishing and (spec["distribution"] != "organic" or spec["is_ai_generated"] or spec.get("first_comment")):
        raise ValueError("Use the app for special distribution, disclosure or manual comments")
    if spec["cta"] == "resource":
        url = urlparse(spec.get("lead_magnet_url") or "")
        if url.scheme != "https" or not url.hostname or spec.get("delivery_checked") is not True:
            raise ValueError("Missing HTTPS download or manual delivery check")
    media, alt = spec.get("media"), spec.get("alt_text")
    if not isinstance(media, list) or not isinstance(alt, list) or len(media) != len(alt):
        raise ValueError("Supply media and matching descriptions in order")
    if any(not isinstance(a, str) or not a.strip() for a in alt):
        raise ValueError("Missing media description")
    carousel = spec["format"] == "carousel"
    if not (3 <= len(media) <= 7 if carousel else len(media) == 1):
        raise ValueError("Expected 3–7 carousel images, one post image or one video")
    if len(set(media)) != len(media):
        raise ValueError("Duplicate media")
    for filename in media:
        file = (folder / filename).resolve()
        if not file.is_relative_to(folder) or not file.is_file() or not file.stat().st_size:
            raise ValueError(f"Missing or unsafe media file {filename}")
        if file.suffix.lower() not in ((".jpg", ".jpeg") if spec["format"] != "reel" else (".mp4", ".mov")):
            raise ValueError("Use JPEG slides or an MP4/MOV Reel")
    brand.check_render(folder, spec)
    if publishing and spec["format"] == "post":
        raise ValueError("Use the app for a single image post")
    if publishing and spec["format"] == "reel" and not spec.get("cover_url"):
        raise ValueError("Provide the approved branded cover_url or select cover.jpg in the app")
    return spec


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/check_post.py <folder>")
    try:
        spec = check(sys.argv[1])
    except (OSError, ValueError, yaml.YAMLError) as exc:
        sys.exit(f"HOLD — {exc}")
    print(f"Local checks passed. Approved = {spec['approved']}. No network calls.")
