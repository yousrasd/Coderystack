---
name: weekly-review
description: Interpret the local seven-day Instagram scorecard and choose a defensible next experiment.
---

Run `python3 scripts/review.py`. The raw folder accepts pull_insights.py JSON and CSV with playbook/insights-template.csv headers. Use the media ID as text, exact publication and capture timestamps including UTC offsets, and cumulative counts. Enter actual zero only if measured. Use blank for unknown. Daily capture or manual day-seven checks avoid gaps from a weekly pull. Unknown distribution stays outside the organic baseline.

## Read the evidence

- Growth = change in account followers over the same calendar week. Log start, end and account-level non-follower reach from Insights, if visible. Never sum per-post reach to estimate unique viewers. Post follows are attribution, not net growth.
- Post conversion = 1,000 × attributed follows / accounts reached. Always show absolute follows and reach. Saves and shares use the same denominator. Shares are not private sends. Never infer non-follower reach from a views percentage. No zero denominator. If follows are unavailable, report the gap and use the preselected secondary signal only as a diagnostic.
- Select one snapshot per ID closest to 168 h within 144–192 h with positive reach. Do not sum daily snapshots or merge different ages. For a corrected record, replace the original CSV row. Report trial, paid, collaboration and unknown distribution separately. Check the raw file for optional watch metrics and units. Never invent completion, swipe-through or retention.
- Record repeated technical questions as anonymized themes. A question about testing a specific device can become a follow-up, never a claimed result.

## Decide

The script shows rolling medians for context. For a new test compare against the preceding 4–8 eligible organic posts with the same format, audience and language, excluding the candidate. Record IDs and valid n. If fewer than four, collect a baseline. Show reach and individual counts alongside rates. A single follow on tiny reach is weak evidence. Never rank on missing metrics.

Choose one variable in advance. Compare three new comparable executions against that fixed baseline. If at least two beat its primary median AND the new median absolute outcome does not drop, schedule one new sequel. If two trail, inspect where people dropped off and change one element. Mixed, tiny or incomplete samples mean retest. These are editorial heuristics, not significance tests. Never permanently retire a topic from a small sample. Revisit on the next cycle.
