#!/usr/bin/env python3
"""Render local brand-kit graphics for posts, carousels, Reel covers and overlays."""
import base64
import html
import json
import mimetypes
import os
import sys
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from playwright.sync_api import sync_playwright

import brand
from diagrams import svg

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / ".claude/skills/ig-carousel/template.html").read_text()
STYLE_KEYS = {"font", "fonts", "fontFamily", "background", "color", "colors", "logo", "style", "css"}
SIZES = {"4:5": (1080, 1350), "1:1": (1080, 1080), "9:16": (1080, 1920)}


@lru_cache
def template():
    return TEMPLATE.replace("{{BRAND}}", brand.stylesheet())


def theme_for(slide, kind):
    if slide.keys() & STYLE_KEYS:
        raise ValueError("Style overrides are not part of the brand kit")
    diagram = slide.get("diagram")
    fixed = {"phone": "mint", "bits": "night", "weights": "paper",
             "memory": "paper", "compare": "rose", "chat": "night"}
    defaults = {"hook": "mint", "cover": "mint", "post": "rose", "cta": "night", "overlay": "night"}
    preferred = fixed.get(diagram, defaults.get(kind, "paper"))
    theme = slide.get("theme", preferred)
    if (theme not in {"mint", "rose", "paper", "night"} or
            diagram in fixed and theme != fixed[diagram] or
            kind in {"hook", "cover"} and theme != "mint"):
        raise ValueError(f"Unsupported brand pairing for {kind} and {diagram or 'text'}. Check the kit backgrounds.")
    return theme


def slide_html(slide, index, total, spec, folder, ratio):
    width, height = SIZES[ratio]
    kind = slide.get("kind", "point")
    if kind not in {"hook", "point", "code", "quote", "cta", "cover", "post", "overlay"}:
        raise ValueError("Unknown slide kind")
    theme = theme_for(slide, kind)
    if spec.get("handle", "@coderystack") != "@coderystack":
        raise ValueError("Use the @coderystack handle")
    handle = "@coderystack"

    def field(name):
        return html.escape(slide.get(name, "").strip())

    parts = []
    if kind in {"quote", "overlay"}:
        if not field("body"):
            raise ValueError(f"Empty {kind}")
    elif not field("headline"):
        raise ValueError("Missing headline")
    if field("label"):
        parts.append(f"<div class='label'>{field('label')}</div>")
    if field("headline"):
        parts.append(f"<h1>{field('headline')}</h1>")
    if field("diagram"):
        parts.append(svg(field("diagram")))
    if field("body"):
        parts.append(f"<p class='body'>{field('body')}</p>")
    if field("mono"):
        parts.append(f"<pre>{field('mono')}</pre>")
    for name in ("example", "footer", "sub"):
        if field(name):
            parts.append(f"<div class='{name}'>{field(name)}</div>")
    if slide.get("image"):
        path = (folder / slide["image"]).resolve()
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"} or not path.is_relative_to(folder.resolve()):
            raise ValueError("Use a local redacted screenshot inside the post folder")
        data = base64.b64encode(path.read_bytes()).decode()
        parts.append(f"<div class='frame'><img src='data:{mimetypes.guess_type(path)[0]};base64,{data}'></div>")
    if field("action"):
        parts.append(f"<div class='action'>{field('action')}</div>")
    mode = "dark" if theme == "night" else "light"
    logo = brand.data_uri(brand.LOGOS[mode], "image/svg+xml")
    number = f"<span>{index:02d} / {total:02d}</span>" if total > 1 else ""
    series = html.escape(spec.get("series", ""))
    if series == "CoderyStack":
        series = ""
    meta = "" if kind == "overlay" else (
        f'<header><img class="logo" src="{logo}" alt="CoderyStack">{number}</header>'
        f'<footer><span>{handle}</span><span>{series}</span></footer>')
    return (template().replace("{{W}}", str(width)).replace("{{H}}", str(height))
            .replace("{{KIND}}", kind).replace("{{THEME}}", theme)
            .replace("{{META}}", meta).replace("{{CONTENT}}", "".join(parts)))


def render(page, markup, ratio, kind, dest):
    width, height = SIZES[ratio]
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(markup, wait_until="load", timeout=30000)
    loaded = page.evaluate("""async () => {
        const faces = Array.from(document.fonts);
        await Promise.all(faces.map(face => face.load()));
        await document.fonts.ready;
        const expected = getComputedStyle(document.documentElement);
        for (const el of document.querySelectorAll('h1, p, pre, .label, .action, .diagram text')) {
            const role = el.matches('pre, .label, .diagram text') ? '--code' : '--social';
            const family = getComputedStyle(el).fontFamily.split(',')[0].replace(/["']/g, '');
            if (family !== expected.getPropertyValue(role).trim().replace(/["']/g, '')) return [];
        }
        return faces.map(face => face.family.replace(/["']/g, ""));
    }""")
    if set(loaded) != {brand.fonts["social"], brand.fonts["code"]}:
        raise ValueError("Brand fonts failed to load")
    if kind != "overlay" and not page.evaluate("""() => {
        const header = document.querySelector('header'), footer = document.querySelector('footer');
        return [header, footer].every(el => el.scrollWidth <= el.clientWidth && el.clientHeight <= 76);
    }"""):
        raise ValueError("Shorten the series name or handle")
    if not page.evaluate("Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)"):
        raise ValueError(f"Broken image on {dest.name}")
    if kind == "overlay":
        if not page.evaluate("""() => {
            const main = document.querySelector('main');
            return main.scrollWidth <= main.clientWidth && main.clientHeight <= 250;
        }"""):
            raise ValueError("Shorten the Reel overlay to three lines")
        page.screenshot(path=dest.with_suffix(".png"), omit_background=True)
        return
    margin = 550 if kind == "cover" else 139
    start = 144 if kind in {"hook", "cover"} else 116
    for size in range(start, 55, -2):
        fits = page.evaluate("""([size, margin]) => {
            const main = document.querySelector('main'), h = main.querySelector('h1');
            if (h) h.style.fontSize = size + 'px';
            const rect = main.getBoundingClientRect();
            return rect.top >= margin && rect.bottom <= innerHeight - margin
              && main.scrollWidth <= main.clientWidth
              && Array.from(main.children).every(el => el.scrollWidth <= el.clientWidth);
        }""", [size, margin])
        if fits:
            break
    else:
        raise ValueError(f"Overflow on {dest.name}. Shorten copy or split slide.")
    page.screenshot(path=dest.with_suffix(".png"))
    page.screenshot(path=dest.with_suffix(".jpg"), quality=95)


def main(folder):
    folder = Path(folder).resolve()
    manifest = folder / "post.yaml"
    post = yaml.safe_load(manifest.read_text()) if manifest.exists() else {}
    if (not isinstance(post, dict) or post.get("approved") or post.get("published_id")
            or (folder / ".publishing").exists() or folder.is_relative_to(ROOT / "content/published")):
        raise ValueError("Preserve approved or published media. Make a fresh draft.")
    spec = json.loads((folder / "slides.json").read_text())
    if spec.keys() & STYLE_KEYS:
        raise ValueError("Style overrides are not part of the brand kit")
    if "theme" in spec:
        raise ValueError("Choose a kit background per graphic, not a global theme")
    slides, single, cover = spec.get("slides", []), spec.get("post"), spec.get("cover")
    overlays = spec.get("overlays", [])
    if (single and (slides or cover)) or not (single or slides or cover):
        raise ValueError("Provide a post, a carousel, or a Reel cover")
    if slides:
        if not 3 <= len(slides) <= 7:
            raise ValueError("Use 3–7 slides")
        if slides[0].get("kind") != "hook" or slides[-1].get("kind") != "cta":
            raise ValueError("Start with a hook and finish with a CTA")
        if any(s.get("kind", "point") not in {"point", "code", "quote"} for s in slides[1:-1]):
            raise ValueError("Use points, code or quotes between the hook and CTA")
    if overlays and not cover:
        raise ValueError("Reel overlays require a cover")
    ratio = spec.get("ratio", "1:1" if single else "4:5")
    if ratio not in {"4:5", "1:1"}:
        raise ValueError("Use 4:5 or 1:1 for feed images")
    if slides and len(slides[0].get("headline", "").split()) > 9:
        raise ValueError("Hook exceeds 9 words")
    brand.fingerprint()
    with TemporaryDirectory(dir=folder) as temp, sync_playwright() as p:
        options = {}
        if os.getenv("CHROME_PATH"):
            options["executable_path"] = os.environ["CHROME_PATH"]
        elif not Path(p.chromium.executable_path).exists() and Path("/Applications/Google Chrome.app").exists():
            options["channel"] = "chrome"
        browser = p.chromium.launch(**options)
        page = browser.new_page(device_scale_factor=1)
        page.context.set_offline(True)
        stage = Path(temp)
        names = []

        def make(slide, name, aspect, index=0):
            dest = stage / name
            dest.parent.mkdir(exist_ok=True)
            markup = slide_html(slide, index, len(slides) if index else 0, spec, folder, aspect)
            kind = slide.get("kind", "point")
            render(page, markup, aspect, kind, dest)
            names.append(name + (".png" if kind == "overlay" else ".jpg"))

        for i, slide in enumerate(slides, 1):
            make(slide, f"slides/{i:02d}", ratio, i)
        if single:
            make(dict(single, kind="post"), "post", ratio)
        if cover:
            make(dict(cover, kind="cover"), "cover", "9:16")
        for i, cue in enumerate(overlays, 1):
            if not isinstance(cue, dict) or cue.keys() - {"body", "theme"}:
                raise ValueError("Each overlay needs body and optional theme")
            make(dict(cue, kind="overlay"), f"overlays/{i:02d}", "9:16")
        if slides:
            columns = min(3 if len(slides) <= 6 else 4, len(slides))
            rows = (len(slides) + columns - 1) // columns
            thumb = 360 if ratio == "1:1" else 450
            page.set_viewport_size({"width": columns * 378 + 18, "height": rows * (thumb + 18) + 18})
            images = []
            for image in sorted(stage.glob("slides/*.jpg")):
                data = base64.b64encode(image.read_bytes()).decode()
                images.append(f'<img width="360" height="{thumb}" src="data:image/jpeg;base64,{data}">')
            page.set_content(f'<body style="background:{brand.colors["paper"]};margin:18px;display:grid;'
                             f'grid-template-columns:repeat({columns},360px);gap:18px">'
                             + "".join(images) + "</body>")
            page.screenshot(path=Path(temp) / "preview.jpg", quality=93)
        browser.close()
        record = brand.receipt(folder, stage, names)
        for image in stage.rglob("*"):
            if image.is_file():
                target = folder / image.relative_to(stage)
                if not target.parent.resolve().is_relative_to(folder):
                    raise ValueError("Unsafe output directory")
                target.parent.mkdir(exist_ok=True)
                image.replace(target)
        report = stage / brand.RECEIPT
        report.write_text(json.dumps(record, indent=2) + "\n")
        report.replace(folder / brand.RECEIPT)
    print(f"Rendered {', '.join(names)} in {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
