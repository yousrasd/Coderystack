---
name: ig-carousel
description: Build original diagram-led English AI and mobile carousels and Reel covers with Playwright.
---

Use examples/pocket-ai/slides.json and its rendered JPEGs as a reference. Write 3–7 slides with a standalone hook and one closing action. For a Reel supply a cover object without slides. See scripts/diagrams.py for the original phone, weights, bits, compare, memory and chat illustrations. They encode this particular lesson. Never reuse those numbers for another model. Create an accurate new diagram, a real annotated screenshot or a code sample for a different lesson. Use a consistent 920×540 SVG viewBox. No pasted remote markup.

The Pocket AI palette is electric blue #3933DC, ink #10102E, ice #F2F2FF, mint #A1F8CE and lilac #B9B4FF. Use theme blue for the illustrated cover, paper for detailed explanation, night for precision diagrams and mint for the main comparison. Set theme per slide. DM Sans carries the headlines and body. IBM Plex Mono is for actual data. Use deliberate line breaks, large type and visual breathing room. Never reduce a deck to six centered paragraphs.

```json
{
  "series": "Pocket AI",
  "slides": [
    {"kind":"hook","theme":"blue","headline":"How AI fits on your phone","diagram":"phone"},
    {"kind":"point","theme":"paper","headline":"Memory has other jobs","diagram":"memory","body":"The app, its working buffers and a growing chat cache need memory too."},
    {"kind":"cta","theme":"blue","headline":"The next experiment","diagram":"chat","action":"Follow for the long chat test."}
  ]
}
```

Optional image paths reference sanitized local files inside the post folder. Code goes in mono. Use OFFLINE=1 to skip Google Fonts or CHROME_PATH to select Chromium. Render with `python3 scripts/render_carousel.py <folder>`. Inspect each JPEG and cover at phone size. Check diagram values, crop, caption, legibility and contrast. The renderer also supplies PNG copies. Use only ordered manifest JPEGs for posting. Never upload entire folders.
