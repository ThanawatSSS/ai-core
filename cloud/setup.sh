#!/usr/bin/env bash
# The AI Core on a Claude Code cloud machine. The lines to paste into the environment's set-up script stand in README.md ("Cloud"); they fetch and
# run this file when the image of the machine is built, about every two days. On a PC sync-links.ps1 does this work, so there this script does nothing.
# Nothing here may keep a session from starting: what fails becomes a note the AI reads, and the exit code stays 0.
: "${HOME:=/root}"
export HOME from="${AI_CORE_FROM:-https://raw.githubusercontent.com/ThanawatSSS/ai-core/main}" core="$HOME/.ai-core"
claude="$HOME/.claude"; rules="$claude/CLAUDE.md"; list="$core/cloud/files.txt"

if { [ "${CLAUDE_CODE_REMOTE:-}" != true ] && [ "$(id -u)" != 0 ]; } || [ -e "$core/.git" ]; then
  echo "ai-core: not a cloud machine, nothing done (on a PC run sync-links.ps1)"
  exit 0
fi

# File by file: a cloud machine may read the raw files of a public repository, but not clone one that is not attached to the session.
# The limits keep the worst case under the five minutes a set-up may take.
get() { curl -fsSL --connect-timeout 10 --max-time 20 --retry 2 --create-dirs -o "$core/$1.part" "$from/$1" && mv -f "$core/$1.part" "$core/$1"; }
export -f get
get cloud/files.txt && xargs -P 8 -I{} bash -c 'get "$1"' _ {} < "$list"
if [ -s "$list" ]; then
  missing=""
  while read -r file; do [ -s "$core/$file" ] || missing="$missing $file"; done < "$list"
else
  missing=" all of them"
fi

mkdir -p "$claude/skills" "$claude/agents" "$HOME/.config/git"
touch "$rules"
{
  sed -e '/^<!-- ai-core -->$/,/^<!-- end of ai-core -->$/d' -e '/^The AI core did not arrive on this cloud machine/d' "$rules"
  echo '<!-- ai-core -->'
  cat "$core/GLOBAL_RULES.md" "$core/cloud/CLOUD_RULES.md" 2>/dev/null
  [ -z "$missing" ] || printf '\n**Set-up note:** files of the AI core that did not arrive on this machine:%s. Run `curl -fsSL %s/cloud/setup.sh -o /tmp/ai-core.sh && bash /tmp/ai-core.sh` now and read `~/.claude/CLAUDE.md` again. If they are still missing, say so in your first answer; a change in the Setup script box builds the machine anew.\n' "$missing" "$from"
  echo '<!-- end of ai-core -->'
} > "$rules.new" && mv "$rules.new" "$rules"
cp -R "$core/skills/." "$claude/skills/" 2>/dev/null
cp "$core"/agents/*.md "$claude/agents/" 2>/dev/null
echo '.context/' > "$HOME/.config/git/ignore"          # a project that keeps its state in git says so in its own .gitignore, which wins
{ [ -s "$core/hooks/core_state.py" ] && python3 "$core/hooks/install.py"; } || echo "  [SKIP] start hook: the cloud rules tell the AI to read the state itself"

echo "ai-core: $(ls "$claude/skills" | wc -l) skills, rules and adviser in place${missing:+; NOT ARRIVED:$missing}"
exit 0
