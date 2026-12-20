# CoderyStack Growth Engine

**AI through a mobile developer’s eyes.** English posts for a global audience. Each episode explains an AI concept through something a viewer can see, test or build on a phone.

[See the six-slide example](examples/pocket-ai/preview.jpg) · [Caption and alt text](examples/pocket-ai/post.yaml) · [Next Reel](examples/pocket-ai/reel.md) · [First month](playbook/30-day-launch.md)

## Brand kit

Every new feed post, carousel and Reel uses the [local brand kit](brand/README.md). The [rendering recipes](.claude/skills/ig-carousel/SKILL.md) cover square and portrait JPEGs, mint Reel covers and transparent overlays. Fonts and logos work offline. Keep brand-render.json alongside slides.json. After a change, render again and inspect the final exports. A pre-kit draft needs a fresh render and review before it can pass the new checks.

Single images use manual publishing. For Reels select the branded cover in the app or provide its public cover_url alongside the approved video URL. The critic checks the actual edited video separately.

## Run a week

From the Coderystack repository with Python 3.10+:

```sh
cd growth-engine
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python scripts/brand.py
python scripts/review.py
python scripts/check_post.py examples/pocket-ai
python -m unittest discover -s tests
```

Open Claude Code here and run `/weekly`, or ask a coding assistant to follow [.claude/commands/weekly.md](.claude/commands/weekly.md). Read [CLAUDE.md](CLAUDE.md) for the editorial rules. No Instagram credentials are required for drafting.

The analyst reads the scorecard, scout checks ideas, strategist chooses a question, writer and designer make the post, critic checks the final files and community drafts replies. The review list lives in content/queue/REVIEW.md. Yousra films, approves, posts and replies.

Personal claims require verified notes. `scripts/brain.sh path` checks BRAIN_DIR, a populated brain/ and then the sibling yousra-projects-brain checkout. No automatic cloning, pushing or private notes in Git. If unavailable, draft technical explainers with independent sources. Keep inbox, queue, archives, analytics, recordings and secrets private. Only sanitized examples belong under examples/.

## Rebuild the example

```sh
python scripts/render_carousel.py examples/pocket-ai
python scripts/check_post.py examples/pocket-ai
```

The renderer creates numbered JPEGs, PNGs and a cover. It checks images and text bounds. The sample includes editable SVG diagrams in scripts/diagrams.py. The preview is a contact sheet. Upload only the six JPEGs in manifest order. For a new post use a new folder inside content/queue/, and keep approved false until the human review.

## Publish and learn

1. Inspect the actual exported media, claim sources, rights, caption and CTA. Check private data, disclosure and accessibility in the app. A script cannot verify these. Set approved to true yourself only after final review. Recheck after any edit.
2. Post manually by default. Record published_id as a quoted string, published_at with offset and the final distribution in post.yaml. Move the folder to content/published/. Use the same ID in analytics. If the app has no numeric ID, use a consistent local ID for manual tracking and reconcile it before importing API data.
3. Copy [the CSV header](playbook/insights-template.csv) to content/insights/raw/manual.csv. Map exports to those fields. For each post record cumulative counts at age seven days, with timestamp and captured_at such as 2026-12-22T13:00:00Z and 2026-12-29T13:00:00Z. Use blank for unavailable values. Run `python scripts/brand.py
python scripts/review.py`. Record weekly account follower change and non-follower reach separately in content/insights/. See [review rules](.claude/skills/weekly-review/SKILL.md).
4. Track absolute follows and follows per 1,000 reached. Compare similar posts at the same age. Treat shares and saves as separate diagnostics. No guaranteed outcomes. Collect more data before dropping an idea.

## Optional Instagram API

Verify the professional account, permissions and supported version for your app in [Meta’s Instagram API collection](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api). Supply IG_ACCESS_TOKEN and IG_USER_ID via environment variables. IG_API_VERSION defaults to v26.0. Never store credentials in a post or command history. Run `python scripts/pull_insights.py 14` to record a snapshot. It cannot reconstruct day-seven numbers later. Inspect missing metrics and use manual capture as needed.

Only a human invokes `python scripts/publish.py content/queue/<folder>` for an approved standard organic post. This sends immediately. Check a separate public HTTPS media_urls entry per file in order, or set MEDIA_BASE_URL with files at /<folder-name>/<filename>. Inspect those URLs yourself. The script cannot verify they match local files. Use the app for trials, disclosures, collaborations, paid distribution and comments. If a .publishing marker exists, reconcile the outcome in Instagram before retrying. If live, record the ID and archive manually. Clear the marker only after confirming there was no publication.
