---
name: brain-sync
description: Locate and read the shared private project notes. Add a fact only on explicit request.
---

From growth-engine, run `scripts/brain.sh path`. Use its absolute result wherever the workflow says `brain/`.
Read `me.md` and `constraints.md` before drafting. Use `scripts/brain.sh read worklog` or
`scripts/brain.sh grep "phrase"`. If the checkout is absent, request its location. Never clone into /tmp,
replace a folder, print entire notes in a handoff, or send private facts to web searches.

Only when explicitly asked to log a verified fact, use `scripts/brain.sh add worklog "Project: fact"`.
The script dates it locally. Choose fisky, agency, decisions, projects, people or constraints for those
subjects. No credentials, employer information, private correspondence, or identifying customer data.
No automatic pull, commit or push. Confirm the file changed. Weekly drafting is read-only.
