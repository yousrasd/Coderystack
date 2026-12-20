#!/usr/bin/env bash
# Local only. Resolve one source for every agent, without altering other checkouts.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
dir="${BRAIN_DIR:-}"
if [[ -z "$dir" ]]; then
  for candidate in "$here/brain" "$here/../../yousra-projects-brain"; do
    if [[ -f "$candidate/me.md" && -f "$candidate/worklog.md" ]]; then
      dir="$candidate"
      break
    fi
  done
fi
for file in me worklog constraints decisions; do
  if [[ -z "$dir" || ! -f "$dir/$file.md" ]]; then
    echo "Missing $file.md. Set BRAIN_DIR to the existing private notes directory." >&2
    exit 1
  fi
done
dir="$(cd "$dir" && pwd -P)"
case "${1:-}" in
  path) echo "$dir" ;;
  grep) grep -in -- "${2:?provide search text}" "$dir"/*.md ;;
  read|add)
    case "${2:-}" in
      me|worklog|fisky|agency|projects|decisions|people|constraints) file="$dir/$2.md" ;;
      *) echo "Unknown brain file" >&2; exit 1 ;;
    esac
    if [[ "$1" == read ]]; then cat "$file"; exit; fi
    python3 - "$file" "${3:?provide a fact}" <<'PY'
from datetime import datetime
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

file, fact = Path(sys.argv[1]), sys.argv[2].strip()
if not fact or len(fact.splitlines()) != 1:
    sys.exit("Provide a single line.")
lines = file.read_text().splitlines()
entry = f"- {datetime.now(ZoneInfo('America/Toronto')):%Y-%m-%d} — {fact}"
if entry not in lines:
    index = next((i for i, line in enumerate(lines) if line.startswith(("- 20", "- <!--"))), len(lines))
    lines.insert(index, entry)
    file.write_text("\n".join(lines) + "\n")
print(f"Saved locally in {file.name}. No git changes staged or pushed.")
PY
    ;;
  *) echo 'usage: scripts/brain.sh path | read FILE | grep TEXT | add FILE FACT' >&2; exit 1 ;;
esac
