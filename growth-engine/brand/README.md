# CoderyStack social brand kit

This folder holds the social assets from the [full kit](../../output/CoderyStack%20Brand%20Kit/). The [design guide](../../output/CoderyStack%20Brand%20Kit/CoderyStack-Brand-Guide.pdf) and [editable layouts](../../output/CoderyStack%20Brand%20Kit/Templates/Editable%20SVG/) are visual references. The renderer also works from this folder alone.

Use [the tokens](Colors/CoderyStack.json), local licensed fonts under Fonts and the original on-light and on-dark SVGs in Logos/SVG. Keep the logo's proportions and half an icon of clear space. Use on-light on mint, rose or paper and on-dark on ink. Keep the handle @coderystack.

| Role | Use |
|---|---|
| Mint #A1F8CE | Primary color, opening slides, Reel covers and positive highlights |
| Rose #FFA9CC | Secondary color, comparison panels, important values and short callouts |
| Ink #0B2521 | Text on light fills, dark diagram and subtitle panels |
| Paper #FAFCF9 | Explanations and text on ink |
| Jade #007A5E | Structural details and emphasis on paper |
| Deep rose #B32660 | Small labels on paper and strong diagram details |

Use DM Sans 800 for social titles, 500 for body and 700 for subtitles. Use IBM Plex Mono 400–600 for labels, numbers and code. Reserve Lato for the website and editorial assets. In video, use paper subtitles on an ink panel, with mint and rose for emphasis. Keep raw footage in its original colors. Apply the kit to graphics, title cards, code, captions, diagrams and the closing frame. Leave the photographed content legible.

## Maintenance

Run `python scripts/brand.py` from growth-engine before production. It compares the bundled files with the full kit if that folder exists. Only after an intentional kit update, run `python scripts/brand.py --sync` to refresh the bundled subset. Keep font licenses alongside their fonts. Review the [rendering recipes](../.claude/skills/ig-carousel/SKILL.md) and color combinations after a kit change. Regenerate sanitized examples, then test. Never bulk-render the live queue.

The renderer records the kit, source and outputs in brand-render.json. The local checker detects changed or missing exports. It cannot see edits inside a video. The critic must watch the final video, compare the graphics and cover with the guide, and record the reviewed file's SHA-256 in post.yaml. Any different video needs a new review. This is separate from the creator's publishing approval.
