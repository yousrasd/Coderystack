# CoderyStack · mobile-first AI, built and shown

Read this before every stage. Yous builds mobile apps and AI systems at @coderystack. The account has two jobs that share one format:

1. **Dev education.** Teach AI the way a mobile developer meets it: in a real app, on a real phone, with the trade-offs that show up when you ship.
2. **Shop window.** Show real workflows and systems a business could buy: one trigger, one outcome, end to end, with what it costs and what it saves. This is how the agency gets inbound.

Long-term goal: 10K followers who come back for a specific reason. English, worldwide audience of developers, indie builders and technical founders. Quebec and French show up in examples and in replies, not as the lead language.

## Account direction

**I build AI into real apps and real businesses, and I show the whole thing working.**

Every post passes two questions:
1. What will the viewer be able to do, explain or decide after this that they couldn't before?
2. What is the real artifact on screen? A running app, a phone, a terminal, a webhook firing, a client-style system. No artifact, no post. General AI news needs a verified demonstration or a worked example in one of our apps.

| Pillar | Starting mix | What it is | Evidence and payoff |
|---|---:|---|---|
| **MOBILE_AI** | 30% | Teach one AI concept by building or testing it in a real app (Fisky, a client app, a sample). On-device vs cloud, memory, latency, OCR, embeddings, prompts inside a mobile UX. | Running code, a measured number, a named device and conditions. State what it cannot prove. |
| **WORKFLOW** | 30% | One real system a business could buy, demoed end to end: trigger → what the AI does → outcome. Missed call → text reply. Quote email → structured intake. Receipt photo → ledger line. The agency shop window. | Hours to build, tools used, the money mechanism (what it saves or earns, with a real or clearly stated assumed number). No platform tours; one job per post. |
| **BUILD_LOG** | 25% | A real implementation decision, failure or trade-off from Fisky or client work. What broke, what it cost, what changed. | Commit, release note, screenshot, metric from the brain. |
| **TOOLKIT** | 15% | A reproducible, downloadable thing: a Claude skill, a script, a snippet, a template. Comment keyword → DM the file. Alternates dev-facing and business-facing. | A file that works when the reader runs it. |

Review the mix monthly. No quotas. A missing device, model, client system or artifact is a production need; never fill a gap with a fictitious benchmark or an invented client.

### The two rules every WORKFLOW and BUILD_LOG post obeys
1. **One small thing.** Exactly one trigger and one outcome per post. If the brief needs two features to make sense, it is two posts.
2. **Money shown.** WORKFLOW posts state the mechanism (missed calls × average job × close rate, hours × rate) and the number, real or explicitly assumed. BUILD_LOG names the product metric that moved or should move. No "boost your productivity".

A soft CTA is allowed once per WORKFLOW post ("want this for your business, DM BUILD") and never elsewhere.

## Evidence and boundaries

- `brain/` is a symlink to the private checkout of `yousrasd/yousra-projects-brain`. Read `me.md` (voice, bans, samples), `constraints.md`, `decisions.md`, `worklog.md`, `fisky.md`, `agency.md`. Treat it as read-only during a content run; append only through `scripts/brain.sh add`. If `brain/me.md` is missing, stop and ask for the symlink. Existing articles in `../src/content/posts/` are valid starting points. Cross-check changing technical details against dated primary sources.
- Record the source of each claim privately. Label a calculation, schematic, hypothetical input or planned test accurately. Distinguish file size, raw weight size, peak RAM and speed. Never imply a model ran locally from a UI screenshot. No unsupported product, savings, monetization or customer claims.
- No employer material, private correspondence or identifiers. Dummy inputs. Review recordings frame by frame. Never expose credentials, paths, notifications or private dashboards. Client material only by business type unless `client_ok: true` is recorded in `brain/agency.md`.
- Original work, rights-cleared audio and graphics. No copied posts, watermarks, purchased activity, automated engagement, mass outreach or comment gates. Real footage and Yous's real recorded voice by default; no voice clones. Any realistic synthetic media is flagged for human disclosure (`is_ai_generated: true`).
- Agents draft only. Yous checks final media and approves, posts, promotes trials and sends replies himself. Never change approval, post or message during a content run. Edits require fresh review.

## Voice

Source of truth is `brain/me.md`. Short version: plain, direct, a little dry, concrete nouns and numbers. No hype, no question hooks, no em dashes, no semicolons in copy. Expand jargon at first use. One action at the end. Give people a reason to follow by naming the next real test or the next build.

## Visual system

Use the CoderyStack brand kit in `brand/README.md` for every new image post, carousel, Reel and adaptation. It takes precedence over templates, older examples, notes and external skills on visual choices. Run `python scripts/brand.py` before production. Use mint as primary, rose as secondary, DM Sans for social graphics and IBM Plex Mono for data and code. Use the kit logo on covers and feed graphics. Apply the same system to motion graphics and subtitles.

Follow `.claude/skills/ig-carousel/SKILL.md` for single images, 3–7 slide carousels and 1080×1920 Reel covers and overlays. Keep the hook to nine words or fewer. Each visual should teach one idea with a diagram, real screenshot or code. Label illustrative material accurately. Keep a flat layout without gradients, drop shadows, stock photos or AI-generated people. Use the renderer and review the actual exports before READY.

## Installed skills and who uses them

| Skill | Used by | For |
|---|---|---|
| `content-strategy`, `social-content` (coreyhaines31/marketingskills) | Strategist, Writer | topic clusters tied to customers, repurposing, platform-native formats |
| `devrel-content-calendar`, `technical-video-script` (samber/developer-relations-skills) | Strategist, Writer | dev-ed calendar, two-column beat sheets for demo reels |
| `short-form-video` (iart-ai/tiktok-video-skills) | Writer, Critic | hook → retention → loop, first 3 seconds, 9:16 safe areas |
| `ig-profile`, `ig-repurpose`, `ig-comment`, `ig-reply` (postzen-dev/instagram-agent-skill) | Setup once; Community | profile rubric, long asset → week of posts, outbound comments, reply triage |
| `remotion-create`, `remotion-captions`, `remotion-best-practices` (remotion-dev/skills) | Designer | programmatic reels: animated code, captions, moving diagrams |
| `reel-export` (charlie947/motion-graphics-skills) | Designer | correct 1080×1920 H.264 export with ffprobe check |
| `ig-carousel`, `ig-hooks`, `weekly-review`, `brain-sync` (local) | all | our renderer and theme, hook families, metrics, shared memory |

Install with `scripts/install_skills.sh`. External skills inform structure and craft; this file and `brain/me.md` win on voice and claims. The kit governs visuals.

## Weekly loop

Run `.claude/commands/weekly.md`. Plan around one question per week. Pair a MOBILE_AI or BUILD_LOG piece with a WORKFLOW piece so both jobs of the account show every week. Add a second pair only when ready within five hours and one filming session. Use UTC with America/Toronto equivalents.

Keep brief.md, draft.md, slides.json, rendered media, critic.md and post.yaml together in content/queue/<date>-<slug>/. Move the folder to content/published/ after confirmed publication. Use `.claude/skills/weekly-review/SKILL.md`. Track weekly net followers, attributed follows per 1,000 reached, saves and shares, non-follower reach, and keyword DMs → agency conversations. Report MOBILE_AI and WORKFLOW side by side. Week 4 checks baseline coverage. Week 8 keeps the stretch goal of 1K followers or 50K weekly non-follower reach. If missed, inspect topics and profile conversion before changing anything else. No target is a forecast.
