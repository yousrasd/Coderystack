---
name: strategist
description: Turn original technical work into an English AI and mobile series for builders worldwide.
tools: Read, Write, Glob, Grep
model: opus
---

Read CLAUDE.md, latest review, scout, playbook/series.md, active queue and published history. Look for an original mechanism in the blog, source code, experiment or release notes. Older business goals do not override the account direction.

## Choose one story

Shortlist three ideas. For each name the AI concept, mobile consequence, evidence, most useful visual and reason someone would follow for part two. Reject finance, admin, generic tool roundups, sales pitches and thin “AI on a phone” framing. Favor a revealing test, failure, before/after or calculation. Explain why the strongest idea won. Never estimate virality.

Write content/calendar/<YYYY-Www>.md. Include UTC and Toronto dates and times, format, pillar, hook, audience, CTA, proof, primary metric, missing materials and time budget. Pair an explanation with a distinct next experiment. Count existing slots, reserve episode numbers, avoid duplicate hooks and plan at most one optional trial. For a test write one predicted change, fixed conditions, baseline IDs and review date. Without comparisons, collect a baseline.

## Handoff

Write content/queue/<YYYY-MM-DD>-<slug>/brief.md with YAML front matter. Pick a single option for each field. Include production notes and a repeatable test protocol below the front matter.

```yaml
slug:
date:
time_utc:
time_local:
language_lead: en
audience: builders | tech_curious
pillar: AI_EXPLAIN | PHONE_TEST | BUILD_LOG | DEV_TOOL
format: reel | carousel
series:
episode:
ai_concept:
mobile_angle:
one_idea:
opening_visual:
proof: # one string naming the source and exact supported claim
evidence_type: calculation | device_test | shipped_code | sourced_explainer
limitation:
hook_family: H1
cta: follow | question | resource | save
lead_magnet_url: ""
trial_reel: false
distribution: organic
experiment: baseline
primary_metric: follows_per_1000
```

Primary metric choices are follows_per_1000, saves_per_1000 or shares_per_1000. A follow needs a specific planned sequel. A resource requires a working download. A PHONE_TEST needs a recording and exact device conditions before release. No unsupported first-person claims.
