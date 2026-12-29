"""Workers of other AI tools without a window: each with its own limit, and a note of what it took.

  python headless.py --tool agy --model gemini-4-neon-xhigh --folder D:/work --brief BRIEF.md --minutes 75
  python headless.py jobs.json            several side by side; at most three per tool (--allow 5 once the user said yes)

jobs.json is a list of {"name", "tool", "model", "folder", "brief", "minutes", "dollars"}. The brief is a file in the folder.
Each job leaves <folder>/.headless/<name>.jsonl (every event) and <name>.json (state, minutes, tokens, dollars, last words).
Tools: agy (Antigravity), opencode. A worker writes in its folder and in temp; it cannot push, publish or read keys.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import threading
import time

HOME = pathlib.Path.home()
PROMPT = "Read {brief} in this folder and do that job. Nobody can answer questions while you work, so decide and say what you decided."
SECRETS = ("*auth.json", "*/.codex/*", "*/.claude/*", "*credentials*", "*.pem", "*.key", "*.env", "*opencode.db*")
SHELL_NO = ("git push*", "git reset*", "git clean*", "git config*", "git remote*", "gh *", "opencode*", "schtasks*", "reg *", "winget*",
            "npm install*", "npm i *", "pip install*", "Remove-Item * -Recurse*", "rm -rf /*", "curl*", "Invoke-WebRequest*", "iwr*",
            "taskkill*", "Stop-Process*", "shutdown*")


def fence(folder: str) -> str:
    """OpenCode's permissions for one worker, as its config."""
    def rule(effect: str, action: str, *what: str) -> list[dict]:
        return [{"action": action, "resource": w, "effect": effect} for w in what]
    inside = (f"{folder}/*", f"{HOME.as_posix()}/AppData/Local/Temp/*")
    rules = rule("allow", "*", "*")
    for action in ("webfetch", "websearch", "subagent", "question", "automation_*", "generate_*"):
        rules += rule("deny", action, "*")
    rules += rule("deny", "external_directory", "*") + rule("allow", "external_directory", *inside, f"{HOME.as_posix()}/.ai-core/*")
    rules += rule("deny", "read", *SECRETS) + rule("deny", "edit", *SECRETS, "C:/*", "D:/*") + rule("allow", "edit", *inside)
    return json.dumps({"permissions": rules + rule("deny", "shell", *SHELL_NO)})


def command(job: dict) -> tuple[list[str], dict[str, str]]:
    folder, prompt = job["folder"], PROMPT.format(brief=job["brief"])
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("ANTHROPIC_", "CLAUDE"))}
    if job["tool"] == "agy":
        return ([shutil.which("agy") or "agy", "-p", prompt, "--model", job["model"], "--mode", "auto", "--add-dir", folder, "--output-format",
                 "stream-json", "--disable-slash-commands", "--print-timeout", f"{job['minutes']}m"], env)
    if job["tool"] == "opencode":
        found = HOME / ".bun/install/global/node_modules/@opencode/cli/bin/opencode.exe"
        env["OPENCODE_CONFIG_CONTENT"] = fence(folder)
        return ([str(found) if found.is_file() else shutil.which("opencode") or "opencode", "run", "--standalone", "--auto", "--format", "json",
                 "--model", job["model"], "--title", job["name"], prompt], env)
    sys.exit(f"no such tool: {job['tool']} (agy, opencode)")


class Note:
    """What a job took so far, from the events of its tool."""

    def __init__(self) -> None:
        self.tokens: collections.Counter = collections.Counter()
        self.dollars, self.last = 0.0, ""

    def hear(self, event: object, deep: int = 0) -> None:
        if deep > 40:
            return
        if isinstance(event, dict):
            done = event.get("result")
            if event.get("event") == "result" and isinstance(done, dict):          # Antigravity: once, at the end
                usage = done.get("usage")
                self.tokens.update({k: v for k, v in usage.items() if type(v) is int} if isinstance(usage, dict) else {})
                self.last = str(done.get("response") or self.last)
                return
            if type(event.get("cost")) in (int, float) and isinstance(event.get("tokens"), dict):          # OpenCode: at every step
                self.dollars += event["cost"]
                for key, n in event["tokens"].items():
                    for k, v in (n.items() if isinstance(n, dict) else (("", n),)):
                        self.tokens[f"{key} {k}".strip()] += v if type(v) is int else 0
                return
            if event.get("type") == "text" and isinstance(event.get("text"), str):
                self.last = event["text"]
        for x in event.values() if isinstance(event, dict) else event if isinstance(event, list) else ():
            self.hear(x, deep + 1)


def work(job: dict) -> None:
    job["name"] = re.sub(r"[^\w-]+", "-", str(job["name"]))[:60]          # it becomes a file name
    out = pathlib.Path(job["folder"]) / ".headless"
    out.mkdir(exist_ok=True)
    note, began, state = Note(), time.time(), "running"

    def write() -> None:
        job["report"] = {"name": job["name"], "tool": job["tool"], "model": job["model"], "state": state, "minutes": round((time.time() - began) / 60, 1),
                         "tokens": dict(note.tokens), "dollars": round(note.dollars, 4), "last": note.last[-4000:]}
        (out / f"{job['name']}.json").write_text(json.dumps(job["report"], ensure_ascii=False, indent=1), encoding="utf-8")

    line, env = command(job)
    quiet = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    with open(out / f"{job['name']}.err", "wb") as errors, open(out / f"{job['name']}.jsonl", "wb") as log:
        try:
            proc = subprocess.Popen(line, cwd=job["folder"], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=errors, creationflags=quiet)
        except OSError as error:
            state = f"could not start {line[0]}: {error.strerror}"
            write()
            print(f"{job['name']}: {state}", flush=True)
            return
        ended = []

        def end(why: str) -> None:
            ended.append(why)
            if os.name == "nt":                                    # with what it started itself
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True, creationflags=quiet)
            proc.kill()

        clock = threading.Timer(job["minutes"] * 60 + 20, end, ["stopped at the time limit"])
        clock.start()
        write()
        for raw in proc.stdout:
            log.write(raw)
            log.flush()
            try:
                note.hear(json.loads(raw))
            except ValueError:
                continue
            if job["dollars"] and note.dollars >= job["dollars"] and not ended:
                end("stopped at the dollar limit")
        code = proc.wait()
        clock.cancel()
    late = time.time() - began >= job["minutes"] * 60              # Antigravity ends by itself at the limit, with a code of its own
    state = ended[0] if ended else "done" if code == 0 else "stopped at the time limit" if late else f"failed with code {code}"
    write()
    print(f"{job['name']}: {state}, {job['report']['minutes']} min, ${note.dollars:.3f}, {dict(note.tokens)}", flush=True)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("jobs", nargs="?", help="a JSON file with several jobs")
    for name in ("tool", "model", "folder", "name"):
        ask.add_argument(f"--{name}")
    ask.add_argument("--brief", default="BRIEF.md")
    ask.add_argument("--minutes", type=float, default=30)
    ask.add_argument("--dollars", type=float, default=0, help="0: no limit (tools that report no price)")
    ask.add_argument("--allow", type=int, default=3, help="sessions per tool at a time")
    want = vars(ask.parse_args())
    jobs = json.loads(pathlib.Path(want["jobs"]).read_text(encoding="utf-8-sig")) if want["jobs"] else [{k: v for k, v in want.items() if v is not None}]
    if not isinstance(jobs, list) or not jobs or not all(isinstance(j, dict) and j.get("tool") in ("agy", "opencode") and all(isinstance(j.get(k), str) for k in ("model", "folder")) for j in jobs):
        ask.error("every job needs a tool (agy or opencode), a model and a folder")
    for i, job in enumerate(jobs, 1):
        for key, value in (("brief", want["brief"]), ("minutes", want["minutes"]), ("dollars", want["dollars"]), ("name", f"{job.get('tool')}-{i}")):
            job.setdefault(key, value)
        job["folder"] = pathlib.Path(job["folder"]).resolve().as_posix()
        if not (pathlib.Path(job["folder"]) / job["brief"]).is_file():
            sys.exit(f"{job['name']}: no {job['brief']} in {job['folder']}")
    many = {t: n for t, n in collections.Counter(j["tool"] for j in jobs).items() if n > want["allow"]}
    if many:
        sys.exit(f"more than {want['allow']} sessions of one tool {many}: ask the user first, then --allow {max(many.values())}")
    threads = [threading.Thread(target=work, args=(job,)) for job in jobs]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    sys.exit(any(j["report"]["state"] != "done" for j in jobs))


if __name__ == "__main__":
    main()
