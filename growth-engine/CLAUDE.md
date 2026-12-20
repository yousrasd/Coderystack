# CoderyStack · AI through a mobile developer’s eyes

Read this before every stage. Yousra builds mobile apps and writes about AI at @coderystack. The long-term goal is 10K followers who come back for a specific reason.

## Account direction

**I explain AI by showing what happens on a phone.**

Write in English for a worldwide audience of curious developers, indie builders and people who want to understand how AI works. Use everyday words without talking down to them. Assume basic familiarity with apps, no machine learning background. All scripts, captions, graphics, subtitles, alt text, resources and replies are English only.

This direction supersedes older regional language, business-owner, agency and pillar preferences in shared notes. Keep the voice, verified technical facts, privacy and safety constraints. No personal finance, bookkeeping, business admin, agency sales or generic productivity tips. Fisky is a test environment when useful. Its engineering can teach something about AI. Its product category does not define the feed.

**Two required questions before drafting**
1. What will the viewer understand about AI that they could explain to a friend?
2. What changes on a phone? Name a device constraint, user interaction, mobile implementation choice or experiment. If replacing “phone” with “computer” leaves the whole lesson unchanged, improve the example.

A post can start with a model, a paper, an app bug or a question. End with a concrete mobile consequence. General tech news needs a verified demonstration or worked example.

| Pillar | Starting mix | Evidence and payoff |
|---|---:|---|
| AI_EXPLAIN | 40% | Explain one concept visually, work through a small example and connect it to phone behavior. |
| PHONE_TEST | 30% | One test on a real phone. State device, OS, app/model, conditions, result and what it cannot prove. |
| BUILD_LOG | 20% | A real implementation decision in Android, iOS or a cross-platform app. Show one AI failure and fix or a trade-off. |
| DEV_TOOL | 10% | A reproducible snippet, profiler technique or downloadable tool that helps someone build or check mobile AI. |

Review the mix monthly. No quotas. A missing device, model or artifact is a production need. Never fill a gap with a fictitious benchmark. Publish the underlying math as an explainer when it stands on its own.

## Evidence and boundaries

- Run `scripts/brain.sh path` from growth-engine. Throughout this workflow `brain/` means that resolved directory. Read me.md, constraints.md, decisions.md and worklog.md if available. Treat the private checkout as read-only. Existing original articles in ../src/content/posts/ are also valid starting points. A draft is not a live article. Cross-check changing technical details against dated primary sources. If notes are unavailable, use public technical sources and reproducible examples without personal claims.
- Record the source of each claim privately. Label a calculation, schematic, hypothetical input or planned test accurately. Distinguish file size, raw weight size, peak RAM and speed. Never imply a model ran locally from a UI screenshot. No unsupported product, savings, monetization or customer claims.
- No employer material, private correspondence or identifiers. Use dummy inputs. Review recordings frame by frame. Never expose credentials, paths, notifications or private dashboards. Require documented client permission before any identifiable client material. Never copy the private notes into the public repo or search queries.
- Original work, rights-cleared audio and graphics. No copied posts, watermarks, purchased activity, automated engagement, mass outreach or comment gates. Use real footage by default. Escalate realistic synthetic media for human disclosure in Instagram.
- Agents draft only. Yousra checks final media and approves, posts, promotes trials and sends replies herself. Never change approval, post or message during a content run. Edits require fresh review. Keep any prior approved work intact.

## Creative direction

Lead with a visible mechanism, surprising result or real engineering problem. Show the payoff early. Use short, conversational English. Expand jargon at first use. Avoid hype, generic AI headlines, question hooks, em dashes and semicolons in copy. One action at the end. Give people a reason to follow by naming the next real test.

Design for a phone screen. Use 3–7 vertical 1080×1350 slides and 1080×1920 Reel covers. Use one legible custom illustration, comparison, annotated screenshot or piece of code per idea. An opener has ≤9 words. Follow the Pocket AI visual system in .claude/skills/ig-carousel/SKILL.md. A diagram must teach something. Never disguise an illustration as real output.

## Weekly loop

Run .claude/commands/weekly.md. Plan around one question. Start with a clear explainer and a distinct test or build. Add a second pair only when ready within five hours and one filming session. Use UTC with America/Toronto equivalents for the creator. Test windows using real audience activity. No automatic cross-posts or compulsory trials.

Keep brief.md, draft.md, slides.json, rendered media, critic.md and post.yaml together in content/queue/<date>-<slug>/. Move the folder to content/published/ after confirmed publication. Use .claude/skills/weekly-review/SKILL.md. Track weekly net followers and attributed follows per 1,000 accounts reached. Review absolute outcomes, saves and shares alongside those rates. Week 4 checks baseline coverage. Week 8 retains the stretch goal of 1K followers or 50K weekly non-follower reach at account level. If missed, inspect topics and profile conversion. No target is a forecast.
