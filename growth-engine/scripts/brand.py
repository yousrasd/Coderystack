"""Portable subset of the CoderyStack kit used by the offline renderer."""
import base64
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "output/CoderyStack Brand Kit"
KIT = ROOT / "brand"
TOKENS = "Colors/CoderyStack.json"
FACES = [
    ("social", "DM Sans/DMSans[opsz,wght].ttf", "100 1000"),
    ("code", "IBM Plex Mono/IBMPlexMono-Regular.ttf", "400"),
    ("code", "IBM Plex Mono/IBMPlexMono-Medium.ttf", "500"),
    ("code", "IBM Plex Mono/IBMPlexMono-SemiBold.ttf", "600"),
]
LOGOS = {mode: f"Logos/SVG/CoderyStack-logo-on-{mode}.svg" for mode in ("light", "dark")}
ASSETS = [TOKENS, *LOGOS.values(), *("Fonts/" + face[1] for face in FACES),
          "Fonts/DM Sans/OFL.txt", "Fonts/IBM Plex Mono/OFL.txt"]
RECEIPT = "brand-render.json"


def sync():
    for name in ASSETS:
        if not (SOURCE / name).is_file():
            raise ValueError(f"Missing original kit file: {name}")
    for name in ASSETS:
        (KIT / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / name, KIT / name)


if __name__ == "__main__" and sys.argv[1:] == ["--sync"]:
    sync()

tokens = json.loads((KIT / TOKENS).read_text())
colors = tokens["brand"]
fonts = tokens["fonts"]


def fingerprint():
    if not all(re.fullmatch(r"#[0-9a-fA-F]{6}", colors.get(key, ""))
               for key in ("mint", "rose", "jade", "deep-rose", "paper", "ink")):
        raise ValueError("Missing or invalid brand color")
    if fonts.get("social") != "DM Sans" or fonts.get("code") != "IBM Plex Mono":
        raise ValueError("Check the social and code fonts against the kit")
    digest = hashlib.sha256()
    for name in ASSETS:
        data = (KIT / name).read_bytes()
        if SOURCE.is_dir() and (SOURCE / name).read_bytes() != data:
            raise ValueError(f"Kit changed: {name}. Review it and run scripts/brand.py --sync.")
        digest.update(data)
    return digest.hexdigest()


def data_uri(name, mime):
    return f"data:{mime};base64," + base64.b64encode((KIT / name).read_bytes()).decode()


def stylesheet():
    rules = [f"--{key}:{value};" for key, value in colors.items()]
    rules += [f'--{role}:"{fonts[role]}";' for role in ("social", "code")]
    css = ":root{" + "".join(rules) + "}"
    for role, path, weight in FACES:
        uri = data_uri("Fonts/" + path, "font/ttf")
        css += (f'@font-face{{font-family:"{fonts[role]}";font-weight:{weight};'
                f'src:url("{uri}") format("truetype");}}')
    return css


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def receipt(folder, rendered, names):
    return {"kit": fingerprint(), "source": file_hash(folder / "slides.json"),
            "assets": {name: file_hash(rendered / name) for name in names}}


def check_render(folder, spec):
    path = folder / RECEIPT
    if not path.is_file():
        raise ValueError("Missing brand render. Render slides.json and review the new files.")
    record = json.loads(path.read_text())
    if (not isinstance(record, dict) or record.get("kit") != fingerprint()
            or record.get("source") != file_hash(folder / "slides.json")):
        raise ValueError("Brand kit or slides.json changed. Render again and review.")
    assets = record.get("assets")
    if not isinstance(assets, dict):
        raise ValueError("Missing brand asset list")
    source = json.loads((folder / "slides.json").read_text())
    if spec["format"] == "reel":
        names = ["cover.jpg"]
        names.extend(f"overlays/{i:02}.png" for i in range(1, len(source.get("overlays", [])) + 1))
    elif spec["format"] == "post":
        names = ["post.jpg"]
    else:
        names = [f"slides/{i:02}.jpg" for i in range(1, len(source.get("slides", [])) + 1)]
    if spec["format"] != "reel" and names != spec["media"]:
        raise ValueError("Use all branded JPEGs in render order.")
    for name in names:
        path = (folder / name).resolve()
        if not path.is_relative_to(folder) or not path.is_file() or assets.get(name) != file_hash(path):
            raise ValueError(f"Missing or changed brand asset {name}. Render again and review.")
    if (spec["format"] == "reel"
            and spec.get("reviewed_reel_sha256") != file_hash(folder / spec["media"][0])):
        raise ValueError("Inspect the final Reel against the kit and record reviewed_reel_sha256.")


if __name__ == "__main__":
    print(f"CoderyStack kit {fingerprint()[:12]}: {fonts['social']}, {fonts['code']}, {', '.join(colors)}")
