"""What a session is told without having to ask. One script for Claude Code and Antigravity; it states facts, and says nothing
where there is nothing to say.

  SessionStart       the project's goal and next step, what was tried, and how old that is
  UserPromptSubmit   (Claude Code) the size of the conversation, once at 300k tokens and again at every further 200k

A hook must never hold up the user's work: whatever goes wrong here ends in an empty answer.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

SHORT = 5_000               # a state file up to this many characters is given whole
SECTION = 1_800             # of a longer one: this much of the goal and of the next step
FIRST, STEP = 300_000, 200_000


def git(folder: pathlib.Path, *what: str) -> str | None:
    """What git answers, or None."""
    try:
        done = subprocess.run(["git", "-C", str(folder), *what], capture_output=True, text=True, timeout=2, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() if done.returncode == 0 else None


def project_folder(cwd: str) -> pathlib.Path | None:
    """The folder whose .context holds the state: the main checkout of this worktree, this folder, or one above it."""
    here = pathlib.Path(cwd).resolve()
    for folder in (here, *here.parents):
        if folder == pathlib.Path.home():
            return None
        own = (folder / ".context" / "PROJECT_STATE.md").is_file()
        dot = folder / ".git"
        if dot.is_file():                                          # a worktree: "gitdir: <main>/.git/worktrees/<name>"; its own copy is an old one
            points = dot.read_text(encoding="utf-8", errors="replace").partition("gitdir:")[2].strip()
            main = (folder / points).resolve().parent.parent.parent if points else folder
            if (main / ".context" / "PROJECT_STATE.md").is_file():
                return main
        if own:
            return folder
        if dot.exists():
            return None
    return None


def cut(text: str, room: int) -> str:
    text = text.strip()
    return text if len(text) <= room else text[:room].rsplit("\n", 1)[0].rstrip() + "\n[... more in the file]"


def ago(seconds: float) -> str:
    for size, name in ((86_400, "day"), (3_600, "hour"), (60, "minute")):
        if seconds >= size:
            n = int(seconds // size)
            return f"{n} {name}{'s' if n > 1 else ''} ago"
    return "just now"


def state_text(folder: pathlib.Path, summarised: bool) -> str:
    file = folder / ".context" / "PROJECT_STATE.md"
    text = re.sub(r"<!--.*?-->\n?", "", file.read_text(encoding="utf-8", errors="replace"), flags=re.S).strip()
    written = file.stat().st_mtime
    span = (f"--since=@{int(written)}", "HEAD")
    if git(folder, "ls-files", "--", str(file)) and git(folder, "diff", "--name-only", "HEAD", "--", str(file)) == "":
        kept = (git(folder, "log", "-1", "--format=%ct %H", "--", str(file)) or "").split()
        if len(kept) == 2:                                         # the file is in git as it stands: a fresh clone's own dates say nothing
            written, span = int(kept[0]), (f"{kept[1]}..HEAD",)
    age = ago(time.time() - written)
    commits = int(git(folder, "rev-list", "--count", *span) or 0)
    lines = [f"ai-core: state of the project in {folder}, from .context/PROJECT_STATE.md (written {age}"
             + (f", {commits} commit{'s' if commits > 1 else ''} since" if commits else "") + ")."]
    if summarised:
        lines.append("The conversation was just summarised. Where the summary and the files differ, the files are right.")
    if len(text) <= SHORT:
        lines.append(text)
    else:
        sections = re.split(r"^(?=## )", text, flags=re.M)[1:]
        title = lambda section: section.splitlines()[0].lstrip("# ").strip()
        goal = next((s for s in sections if "goal" in title(s).lower()), sections[0] if sections else text)
        following = next((s for s in reversed(sections) if "next" in title(s).lower() and s is not goal), None)
        lines += [cut(s, SECTION) for s in (goal, following) if s]
        rest = [title(s) for s in sections if s is not goal and s is not following]
        if rest:
            lines.append("Also in the file: " + "; ".join(rest) + ".")
    tried = folder / ".context" / "TRIED.md"
    if tried.is_file():
        rows = [line for line in tried.read_text(encoding="utf-8", errors="replace").splitlines() if line.startswith("- ")]
        if rows:
            lines.append(f"Tried before (.context/TRIED.md, {len(rows)} lines):\n" + "\n".join(row[:220] for row in rows[:12]))
    return "\n\n".join(lines)


def last_size(transcript: str) -> int:
    """The tokens of the last call in a Claude Code log, read from its end."""
    with open(transcript, "rb") as log:
        end = log.seek(0, os.SEEK_END)
        for size in (400_000, 4_000_000, 24_000_000):
            log.seek(max(0, end - size))
            for line in reversed(log.read().split(b"\n")):
                if b'"assistant"' in line and b'"usage"' in line:
                    try:
                        row = json.loads(line)
                    except ValueError:
                        continue
                    if row.get("type") != "assistant":
                        continue
                    use = (row.get("message") or {}).get("usage") or {}
                    total = sum(use.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
                    if total and not row.get("isSidechain"):
                        return total
            if size >= end:
                break
    return 0


def size_text(asked: dict) -> str:
    tokens = last_size(asked["transcript_path"])
    mark = pathlib.Path(tempfile.gettempdir()) / "ai-core" / (hashlib.sha1(str(asked.get("session_id")).encode()).hexdigest() + ".size")
    level = 0 if tokens < FIRST else (tokens - FIRST) // STEP + 1
    kept = mark.read_text() if mark.is_file() else ""
    told = int(kept) if kept.isdigit() else 0
    if level != told:
        mark.parent.mkdir(parents=True, exist_ok=True)
        mark.write_text(str(level))                                # a summarised conversation is small again and starts over
    if level <= told:
        return ""
    return (f"ai-core: this conversation holds {tokens // 1000}k tokens. The user keeps one long chat for work that improves or decides as it "
            "goes, and wants a fresh session proposed only in the cases Rule 5 names: the next work has its steps fixed, the work goes in "
            "circles, or errors come from stale context.")


def main() -> None:
    asked = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    if "hookEventName" in asked:                                   # Antigravity
        roots = [asked.get("cwd"), *(asked.get("workspacePaths") or [])]
        folder = next((f for f in (project_folder(r) for r in roots if r) if f), None)
        text = state_text(folder, False) if folder else ""
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": text}}]} if text else {}))
        return
    event, text = asked.get("hook_event_name"), ""
    if event == "SessionStart":
        folder = project_folder(asked.get("cwd") or os.getcwd())
        text = state_text(folder, asked.get("source") == "compact") if folder else ""
    elif event == "UserPromptSubmit":
        text = size_text(asked)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}} if text else {}))


if __name__ == "__main__":
    try:
        main()
    except Exception:                                              # see above: never in the user's way
        print("{}")
