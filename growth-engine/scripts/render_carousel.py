#!/usr/bin/env python3
"""Render a post's slides.json or cover, rejecting missing images and unsafe crops."""
import base64
import html
import json
import mimetypes
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import sync_playwright

from diagrams import svg

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / ".claude/skills/ig-carousel/template.html").read_text()
SIZES = {"4:5": (1080, 1350), "1:1": (1080, 1080), "9:16": (1080, 1920)}


def slide_html(slide, index, total, spec, folder, ratio):
    width, height = SIZES[ratio]
    kind = slide.get("kind", "point")
    theme = slide.get("theme", spec.get("theme", "light"))
    if theme not in {"light", "paper", "dark", "blue", "night", "mint"} or kind not in {"hook", "point", "code", "quote", "cta", "cover"}:
        raise ValueError("Unknown theme or slide kind")
    handle = html.escape(spec.get("handle", "@coderystack"))

    def field(name):
        return html.escape(slide.get(name, "").strip())

    parts = []
    if kind == "quote":
        if not field("body"):
            raise ValueError("Empty quote")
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
    series = html.escape(spec.get("series", "CODERYSTACK"))
    meta = "" if kind == "cover" else (
        f"<header><span><i class='mark'></i>{series}</span><span>{index:02d} / {total:02d}</span></header>"
        f"<footer><span>{handle}</span><span>{'⟶' if index < total else ''}</span></footer>")
    return (TEMPLATE.replace("{{W}}", str(width)).replace("{{H}}", str(height))
            .replace("{{THEME}}", theme).replace("{{KIND}}", kind)
            .replace("{{META}}", meta).replace("{{CONTENT}}", "".join(parts)))


def render(page, markup, ratio, kind, dest):
    width, height = SIZES[ratio]
    page.set_viewport_size({"width": width, "height": height})
    page.set_content(markup, wait_until="load", timeout=30000)
    page.evaluate("document.fonts.ready")
    if not page.evaluate("Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)"):
        raise ValueError(f"Broken image on {dest.name}")
    margin = 436 if kind == "cover" else 139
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
    folder = Path(folder)
    spec = json.loads((folder / "slides.json").read_text())
    slides = spec.get("slides", [])
    if slides and not 3 <= len(slides) <= 7:
        raise ValueError("Use 3–7 slides")
    if not slides and not spec.get("cover"):
        raise ValueError("Provide slides or a cover")
    if slides and (slides[0].get("kind") != "hook" or slides[-1].get("kind") != "cta"):
        raise ValueError("Start with a hook and finish with a CTA")
    if slides and len(slides[0]["headline"].split()) > 9:
        raise ValueError("Hook exceeds 9 words")
    with TemporaryDirectory(dir=folder) as temp, sync_playwright() as p:
        options = {}
        if os.getenv("CHROME_PATH"):
            options["executable_path"] = os.environ["CHROME_PATH"]
        elif not Path(p.chromium.executable_path).exists() and Path("/Applications/Google Chrome.app").exists():
            options["channel"] = "chrome"
        browser = p.chromium.launch(**options)
        page = browser.new_page(device_scale_factor=1)
        if os.getenv("OFFLINE"):
            page.route("https://**/*", lambda route: route.abort())
        for i, slide in enumerate(slides, 1):
            ratio = spec.get("ratio", "4:5")
            markup = slide_html(slide, i, len(slides), spec, folder, ratio)
            render(page, markup, ratio, slide.get("kind"), Path(temp) / f"{i:02d}")
        if spec.get("cover"):
            markup = slide_html(dict(spec["cover"], kind="cover"), 0, 0, spec, folder, "9:16")
            render(page, markup, "9:16", "cover", Path(temp) / "cover")
        if slides:
            columns = min(3 if len(slides) <= 6 else 4, len(slides))
            rows = (len(slides) + columns - 1) // columns
            page.set_viewport_size({"width": columns * 378 + 18, "height": rows * 468 + 18})
            images = []
            for image in sorted(Path(temp).glob("[0-9][0-9].jpg")):
                data = base64.b64encode(image.read_bytes()).decode()
                images.append(f'<img width="360" height="450" src="data:image/jpeg;base64,{data}">')
            page.set_content(f'<body style="background:#e4e5ef;margin:18px;display:grid;'
                             f'grid-template-columns:repeat({columns},360px);gap:18px">'
                             + "".join(images) + "</body>")
            page.screenshot(path=Path(temp) / "preview.jpg", quality=93)
        browser.close()
        for image in Path(temp).iterdir():
            target = folder if image.stem in {"cover", "preview"} else folder / "slides"
            target.mkdir(exist_ok=True)
            image.replace(target / image.name)
    print(f"Rendered {len(slides)} slides, cover={bool(spec.get('cover'))} in {folder}")


if __name__ == "__main__":
    main(sys.argv[1])
