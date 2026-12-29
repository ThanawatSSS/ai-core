"""Put core_state.py into Claude Code's settings and into Antigravity's ai-core plugin. Safe to run again; touches nothing else."""
import json
import pathlib
import shutil
import sys

HOME = pathlib.Path.home()
SCRIPT = pathlib.Path(__file__).resolve().with_name("core_state.py")
# Python leaves with 2 when its script is gone, and to Claude Code 2 means "block this prompt". So the script is looked for first.
RUN = "import os, runpy; p = '%s'; os.path.isfile(p) and runpy.run_path(p, run_name='__main__')" % SCRIPT.as_posix().replace("'", "\\'")


def save(file: pathlib.Path, data: dict, old: str | None) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if old is not None and json.loads(old) == data:
        print(f"  [OK] Hooks present: {file}")
        return
    backup = file.with_name(file.name + ".before-ai-core.bak")
    if old is not None and not backup.exists():
        shutil.copy2(file, backup)
    file.write_text(text, encoding="utf-8", newline="\n")
    print(f"  [UPDATED] Hooks written: {file}")


def claude() -> None:
    file = HOME / ".claude" / "settings.json"
    old = file.read_text(encoding="utf-8-sig") if file.is_file() else None
    data = json.loads(old) if old else {}                    # a settings file that is not JSON stops here, untouched
    command = f'"{sys.executable}" -c "{RUN}"'
    for event in ("SessionStart", "UserPromptSubmit"):
        groups = data.setdefault("hooks", {}).setdefault(event, [])
        mine = next((h for g in groups for h in g.get("hooks", []) if SCRIPT.name in h.get("command", "")), None)
        if mine is None:
            groups.append({"hooks": [{"type": "command", "command": command, "timeout": 10}]})
        else:
            mine["command"] = command
    file.parent.mkdir(parents=True, exist_ok=True)
    save(file, data, old)


def antigravity() -> None:
    plugin = HOME / ".gemini" / "config" / "plugins" / "ai-core"
    if not plugin.is_dir():
        print("  [SKIP] Antigravity plugin not found")
        return
    file = plugin / "hooks.json"
    old = file.read_text(encoding="utf-8") if file.is_file() else None
    data = json.loads(old) if old else {}
    data["ai-core-state"] = {"SessionStart": [{"type": "command", "command": f'python "{SCRIPT}"', "timeout": 10}]}
    save(file, data, old)


if __name__ == "__main__":
    claude()
    antigravity()
