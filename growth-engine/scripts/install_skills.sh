#!/usr/bin/env bash
# Install the external skills the engine relies on (from skills.sh). Run from growth-engine/. Idempotent.
set -euo pipefail
add() { npx -y skills add "$1" --skill "$2" -y || echo "failed: $1 $2"; }
add https://github.com/coreyhaines31/marketingskills content-strategy
add https://github.com/coreyhaines31/marketingskills social-content
add https://github.com/samber/developer-relations-skills technical-video-script
add https://github.com/samber/developer-relations-skills devrel-content-calendar
add https://github.com/iart-ai/tiktok-video-skills short-form-video
add https://github.com/postzen-dev/instagram-agent-skill ig-profile
add https://github.com/postzen-dev/instagram-agent-skill ig-repurpose
add https://github.com/postzen-dev/instagram-agent-skill ig-comment
add https://github.com/postzen-dev/instagram-agent-skill ig-reply
add https://github.com/remotion-dev/skills remotion-create
add https://github.com/remotion-dev/skills remotion-captions
add https://github.com/remotion-dev/skills remotion-best-practices
add https://github.com/charlie947/motion-graphics-skills reel-export
echo "Installed into .claude/skills/. Review each SKILL.md once; Use brand/README.md for visuals and CLAUDE.md and brain/me.md for voice and claims."
