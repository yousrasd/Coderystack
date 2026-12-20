"""Original SVG illustrations in the CoderyStack palette. All artwork is local and editable."""
from html import escape

from brand import colors, fonts

INK, JADE, MINT, ROSE, PAPER = (colors[key] for key in ("ink", "jade", "mint", "rose", "paper"))
MONO = fonts["code"]
DEEP_ROSE = colors["deep-rose"]


def text(x, y, value, size=34, color=INK, weight=600, anchor="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{MONO}" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>')


def box(x, y, w, h, color, r=10, stroke="none", sw=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" stroke="{stroke}" stroke-width="{sw}"/>'


def path(d, stroke, sw=3, fill="none"):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'


def phone():
    # Oblique projection. Four distinct silicon layers float above the phone.
    parts = []
    for x, y, size in [(106, 177, 15), (745, 96, 19), (808, 306, 10), (176, 462, 12)]:
        parts.append(path(f"M{x-size} {y}h{size*2}M{x} {y-size}v{size*2}", JADE, 5))
    transform = 'matrix(.89 -.46 .89 .46 40 360)'
    for i in range(26, -1, -3):
        parts.append(f'<g transform="translate(0 {i}) {transform}">' + box(0, 0, 584, 303, INK, 51, MINT if i in (26, 2) else INK, 3) + '</g>')
    parts.append(f'<g transform="{transform}">' + box(0, 0, 584, 303, INK, 51, PAPER, 5)
                 + box(13, 13, 558, 277, MINT, 41, INK, 3))
    for x in range(60, 555, 24):
        for y in range(33, 275, 24):
            parts.append(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{JADE}"/>')
    parts.append(box(29, 106, 18, 91, INK, 9) + box(545, 94, 6, 115, INK, 3) + '</g>')
    for level in range(4):
        y = 345 - 48 * level
        face = ROSE if level == 3 else PAPER
        parts.append(f'<g transform="translate(456 {y})">')
        parts.append(path("M-181 0 L0 92 181 0 V20 L0 112 -181 20 Z", INK, 5, INK))
        parts.append(path("M-181 0 L0 -92 181 0 0 92 Z", INK, 5, face))
        for i in range(12):
            x = -164 + i * 13
            parts.append(path(f"M{x} {12+(x+164)*.51}v8", ROSE if level == 3 else MINT, 4))
        if level == 3:
            parts.append('<g transform="matrix(.9 -.46 .9 .46 0 0)">')
            for i in range(-82, 83, 15):
                for s in (-1, 1):
                    parts.append(path(f"M{i} {s*98}v{-s*13}M{s*98} {i}h{-s*13}", INK, 2))
            parts.append(box(-76, -76, 152, 152, INK, 18))
            parts.append(text(0, 25, "AI", 76, ROSE, 600, "middle") + "</g>")
        parts.append("</g>")
    return "".join(parts)


def weights():
    parts = []
    for row in range(5):
        for col in range(6):
            x, y = 20 + 149 * col, 35 + 77 * row
            active = (col, row) == (3, 2)
            value = ((row * 29 + col * 13 + 7) % 99 - 45) / 100
            parts.append(box(x, y, 136, 65, JADE if active else MINT, 10))
            parts.append(text(x + 68, y + 44, f"{value:+.2f}", 32, PAPER if active else INK, 500, "middle"))
    parts.append(text(460, 496, "3,000,000,000 × 16 bits ÷ 8 = 6 GB", 38, JADE, 600, "middle"))
    return "".join(parts)


def bits():
    parts = []
    for y, n, color in [(88, 16, ROSE), (347, 4, MINT)]:
        parts.append(text(20, y - 28, f"{n} bits per weight", 37, color))
        for i in range(n):
            parts.append(box(20 + 55*i, y, 45, 105, color, 8, color))
        if n == 4:
            parts.append(text(305, y+66, "2⁴ = 16 codes", 40, MINT))
    return "".join(parts)


def compare():
    parts = []
    for i, (label, n, value) in enumerate([("16-bit", 4, "6 GB"), ("8-bit", 2, "3 GB"), ("4-bit", 1, "1.5 GB")]):
        y = 75 + i * 160
        parts.append(text(10, y+50, label, 36))
        for j in range(n):
            parts.append(box(186 + j*131, y-13, 122, 91, DEEP_ROSE if i == 2 else INK, 9))
        parts.append(text(904, y+50, value, 41, INK, 600, "end"))
    return "".join(parts)


def memory():
    parts = [box(25, 15, 297, 500, INK, 53), box(36, 26, 275, 478, PAPER, 45), box(125, 42, 98, 19, INK, 10)]
    for y, h, color, label in [(82, 85, DEEP_ROSE, "App + system"), (174, 64, MINT, "Working buffers"),
                                (245, 82, ROSE, "KV cache"), (334, 152, JADE, "Model weights")]:
        mid = y + h//2
        parts.extend([box(53, y, 241, h, color, 14), path(f"M294 {mid}H411", INK, 2),
                      text(440, mid+14, label, 39)])
    return "".join(parts)


def chat():
    parts = []
    for x, n, title in [(40, 1, "Short chat"), (520, 6, "Long chat")]:
        parts.append(box(x, 10, 345, 410, "none", 44, ROSE, 4))
        parts.append(box(x+131, 30, 83, 12, ROSE, 6))
        for i in range(n):
            parts.append(box(x + (41 if i % 2 else 110), 72 + i*54, 194 if i%3 else 170, 38,
                             PAPER if i % 2 else MINT, 18))
        parts.append(text(x+172, 488, title, 35, PAPER, 600, "middle"))
    parts.append(path("M411 224h79m-28 -28 28 28-28 28", MINT, 6))
    return "".join(parts)


def svg(name):
    draw = {"phone": phone, "weights": weights, "bits": bits, "compare": compare, "memory": memory, "chat": chat}
    return f'<svg class="diagram {name}" viewBox="0 0 920 540" aria-hidden="true">{draw[name]()}</svg>'
