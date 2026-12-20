---
name: ig-carousel
description: Use the CoderyStack brand kit for every feed image, carousel, Reel cover, overlay and video handoff.
---

Read brand/README.md before designing. Run `python scripts/brand.py` from growth-engine. A mismatch is a design issue. Never improvise a substitute logo, font or palette. Preserve original footage and screenshots.

Write slides.json in the draft folder. Choose one of these recipes. Use the actual evidence, not the sample numbers. The renderer supplies the logo, contrast, handle and slide numbers automatically.

## Single image

```json
{"post":{"label":"Model weights","headline":"6 GB becomes 1.5 GB.","body":"Three billion weights at 16 bits, then 4 bits. Raw storage only."}}
```

Default square, or add top-level `"ratio":"4:5"` for portrait. Deliver post.jpg with one description and `format: post`.

## Carousel

```json
{
  "series":"Pocket AI",
  "slides":[
    {"kind":"hook","headline":"3 billion weights in 1.5 GB","diagram":"phone"},
    {"kind":"point","headline":"Keep the count. Cut the precision.","diagram":"bits"},
    {"kind":"point","headline":"A quarter of the raw storage","diagram":"compare"},
    {"kind":"cta","headline":"The next phone test","diagram":"chat","action":"Follow for the offline test."}
  ]
}
```

Use 3–7 slides at 1080×1350, a standalone hook of at most nine words, then point, code or quote slides and one final CTA. Use one idea per frame. Deliver only the numbered JPEGs in order. Use a redacted local image via `image`, or add original 920×540 diagrams to scripts/diagrams.py. Use the kit tokens for fills and text. Never imply a schematic is measured output.

## Reel

```json
{
  "cover":{"headline":"AI in airplane mode","diagram":"phone"},
  "overlays":[
    {"body":"Turn off Wi-Fi and mobile data."},
    {"body":"Try a new prompt.","theme":"mint"},
    {"body":"Check the result.","theme":"rose"}
  ]
}
```

Deliver cover.jpg separately. Overlay captions are 1080×1920 transparent PNGs in overlays/, in beat order. Map each to the timecodes in draft.md. Use them on the actual video or use the equivalent kit styles in a motion editor. Keep text out of controls and away from evidence. Use the real logo on the cover and on designed end cards. Do not stamp every frame. Export the real video as reel.mp4. A cover, mockup or set of overlays cannot pass as a completed Reel.

## Render and review

Run `python scripts/render_carousel.py <folder>` with the project virtualenv. It uses local fonts offline. Set CHROME_PATH only to select another browser. Use the default background for each diagram. Plain cards can set theme to mint, rose, paper or night. Hooks and covers use mint. The phone uses mint, weights and memory use paper, compare uses rose, bits and chat use night. Avoid a global theme or any custom style override.

Inspect the exports at phone size, including the center square crop of a Reel cover. Check headlines, diagrams, captions, contrast and matching alt text. Keep brand-render.json with the draft. Never hand-edit that file. Re-render and re-review after any change. Leave approved, published or pending work untouched.
