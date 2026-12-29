"""python -m unittest discover -s tests   (in ~/.ai-core; standard library only)"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

CORE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CORE / "tools"))
import headless  # noqa: E402
import hunt  # noqa: E402
import usage_report  # noqa: E402

LONG = "# State\n<!-- not for the reader -->\n## 1. Active goal\n- Win the race\n## 2. Locks\n" + "- a lock\n" * 900 + "## 8. Next exact step\n1. Change the tyres\n"


def ask(payload, raw=None):
    done = subprocess.run([sys.executable, str(CORE / "hooks/core_state.py")], input=raw if raw is not None else json.dumps(payload).encode(),
                          capture_output=True, timeout=20)
    return json.loads(done.stdout.decode("utf-8"))


def log(folder, *sizes):
    """A Claude Code log whose calls held so many tokens."""
    path = pathlib.Path(folder) / "log.jsonl"
    rows = [{"type": "assistant", "message": {"id": f"m{i}", "model": "claude-opus-5-6", "usage": {
        "input_tokens": 2, "cache_read_input_tokens": n - 2, "output_tokens": 0}}} for i, n in enumerate(sizes)]
    path.write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n" + json.dumps({"type": "user", "message": {"content": "x" * 500_000}}), encoding="utf-8")
    return str(path)


class StartHook(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)
        self.root = pathlib.Path(self.box.name).resolve() / "งาน"
        (self.root / ".context").mkdir(parents=True)
        (self.root / ".context/PROJECT_STATE.md").write_text(LONG, encoding="utf-8")

    def told(self, cwd=None, **more):
        answer = ask({"hook_event_name": "SessionStart", "source": "startup", "cwd": str(cwd or self.root), **more})
        return answer.get("hookSpecificOutput", {}).get("additionalContext", "")

    def test_a_session_is_told_goal_next_step_and_what_was_tried(self):
        (self.root / ".context/TRIED.md").write_text("# Tried\n## tyres\n- FAILS | soft tyres -> 3 laps | too hot (2026-12-01)\n", encoding="utf-8")
        (self.root / "src").mkdir()
        text = self.told(self.root / "src")                          # started in a folder of the project
        for part in ("Win the race", "Change the tyres", "soft tyres -> 3 laps", "Also in the file: 2. Locks."):
            self.assertIn(part, text)
        self.assertNotIn("not for the reader", text)
        self.assertLess(len(text), 10_000)                           # Claude Code cuts a hook's text there

    def test_a_worktree_is_told_the_state_of_its_main_checkout(self):
        tree = pathlib.Path(self.box.name).resolve() / "tree"
        tree.mkdir()
        (tree / ".git").write_text(f"gitdir: {self.root.as_posix()}/.git/worktrees/tree\n", encoding="utf-8")
        self.assertIn("Win the race", self.told(tree))
        (tree / ".context").mkdir()                                  # the state is in git, so the worktree has an old copy of it
        (tree / ".context/PROJECT_STATE.md").write_text("## 1. Goal\n- Old news\n", encoding="utf-8")
        self.assertIn("Win the race", self.told(tree))
        self.assertNotIn("Old news", self.told(tree))

    def test_a_state_in_git_is_as_old_as_its_commit(self):
        """A fresh clone gives every file the hour of the clone."""
        def git(*what, day="2026-02-01"):
            subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@t.invalid", *what], check=True, capture_output=True,
                           env={**os.environ, "GIT_AUTHOR_DATE": f"{day}T00:00:00Z", "GIT_COMMITTER_DATE": f"{day}T00:00:00Z"})
        git("init", "-q")
        git("add", "-f", ".")
        git("commit", "-qm", "state", day="2026-01-01")
        (self.root / "page.html").write_text("x")
        git("add", "-A")
        git("commit", "-qm", "work")
        self.assertRegex(self.told(), r"written \d+ days ago, 1 commit since\)")
        with open(self.root / ".context/PROJECT_STATE.md", "a", encoding="utf-8") as state:
            state.write("2. And the oil\n")
        self.assertIn("(written just now)", self.told())

    def test_nothing_is_said_where_there_is_no_state_or_no_sense(self):
        self.assertEqual(ask({"hook_event_name": "SessionStart", "cwd": self.box.name}), {})
        self.assertEqual(ask(None, raw=b"not json"), {})
        self.assertEqual(ask(None, raw=b""), {})
        self.assertEqual(ask({"hook_event_name": "UserPromptSubmit", "session_id": "x", "transcript_path": "C:/none.jsonl"}), {})

    def test_after_a_summary_the_files_are_named_as_right(self):
        self.assertIn("the files are right", self.told(source="compact"))
        self.assertNotIn("the files are right", self.told())

    def test_antigravity_gets_its_own_form(self):
        answer = ask({"hookEventName": "SessionStart", "cwd": self.box.name, "workspacePaths": [str(self.root)]})
        self.assertIn("Win the race", answer["injectSteps"][0]["systemMessage"]["systemMessage"])
        self.assertEqual(ask({"hookEventName": "SessionStart", "cwd": self.box.name}), {})

    def test_the_size_is_told_once_at_each_step_and_again_after_a_summary(self):
        me = {"hook_event_name": "UserPromptSubmit", "session_id": f"test-{time.time_ns()}"}
        said = [bool(ask({**me, "transcript_path": log(self.box.name, 100_000, n)})) for n in (290_000, 310_000, 490_000, 510_000, 120_000, 305_000)]
        self.assertEqual(said, [False, True, False, True, False, True])


def bash():
    """Git's own bash: on Windows a plain "bash" may belong to another system."""
    if os.name != "nt":
        return "bash"
    where = subprocess.run(["git", "--exec-path"], capture_output=True, text=True).stdout.strip()
    return str(pathlib.Path(where).parents[2] / "bin/bash.exe")


class Cloud(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.addCleanup(self.box.cleanup)
        self.home = pathlib.Path(self.box.name).resolve() / "home"
        (self.home / "bin").mkdir(parents=True)
        (self.home / "bin/python3").write_text(f'#!/bin/sh\nexec "{pathlib.Path(sys.executable).as_posix()}" "$@"\n', newline="\n")
        (self.home / "bin/python3").chmod(0o755)

    def run_lines(self, lines, **env):
        env = {**{k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_REMOTE"}, "HOME": str(self.home), "USERPROFILE": str(self.home), **env}
        return subprocess.run([bash(), "-c", 'PATH="$HOME/bin:$PATH"\n' + lines], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)

    def set_up(self, source=CORE, **env):
        done = self.run_lines(f"bash '{(CORE / 'cloud/setup.sh').as_posix()}'", **{"CLAUDE_CODE_REMOTE": "true", "AI_CORE_FROM": source.as_uri(), **env})
        self.assertEqual(done.returncode, 0, done.stderr)            # anything else keeps the session from starting
        return done.stdout

    def rules(self):
        return (self.home / ".claude/CLAUDE.md").read_text(encoding="utf-8")

    def test_the_list_names_every_file_a_cloud_machine_needs(self):
        ask_git = "git ls-files GLOBAL_RULES.md agents cloud/CLOUD_RULES.md hooks skills templates tools"
        want = subprocess.run(ask_git.split(), cwd=CORE, capture_output=True, text=True).stdout.split()
        self.assertEqual((CORE / "cloud/files.txt").read_text().split(), want, f"renew the list: {ask_git} > cloud/files.txt")

    def test_a_new_machine_gets_rules_skills_adviser_and_hook_beside_what_was_there(self):
        claude = self.home / ".claude"
        claude.mkdir()
        (claude / "CLAUDE.md").write_text("Mine.\n")
        (claude / "settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "theirs"}]}]}}))
        for _ in range(2):                                           # a second run changes nothing
            self.assertIn("in place", self.set_up())
            self.assertEqual([self.rules().count(part) for part in ("Mine.", "# Global AI Core Rules", "# Cloud Rules", "Set-up note")], [1, 1, 1, 0])
        self.assertEqual({p.name for p in (claude / "skills").iterdir()}, {p.name for p in (CORE / "skills").iterdir()})
        self.assertEqual((claude / "agents/advisor.md").read_bytes(), (CORE / "agents/advisor.md").read_bytes())
        hooks = json.loads((claude / "settings.json").read_text())["hooks"]
        self.assertEqual((sorted(hooks), hooks["Stop"][0]["hooks"][0]["command"]), (["SessionStart", "Stop", "UserPromptSubmit"], "theirs"))
        self.assertIn("core_state.py", hooks["SessionStart"][0]["hooks"][0]["command"])
        self.assertEqual((self.home / ".config/git/ignore").read_text(), ".context/\n")

    def test_the_hook_speaks_and_a_hook_whose_script_is_gone_blocks_nobody(self):
        """Python leaves with 2 when its script is missing, and 2 blocks the prompt."""
        self.set_up()
        work = self.home / "งาน"
        (work / ".context").mkdir(parents=True)
        (work / ".context/PROJECT_STATE.md").write_text(LONG, encoding="utf-8")
        (self.home / "asked.json").write_text(json.dumps({"hook_event_name": "SessionStart", "cwd": str(work)}))
        command = json.loads((self.home / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"]
        self.assertIn("Win the race", self.run_lines(command + ' < "$HOME/asked.json"').stdout)
        (self.home / ".ai-core/hooks/core_state.py").unlink()
        done = self.run_lines(command + ' < "$HOME/asked.json"')
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def test_what_did_not_arrive_is_told_to_the_ai(self):
        half = self.home.parent / "half"
        shutil.copytree(CORE, half, ignore=shutil.ignore_patterns(".git", ".cache", "bug-hunt", "__pycache__"))
        self.set_up(half)
        self.assertRegex(self.rules(), r"did not arrive on this machine: skills/bug-hunt/SKILL\.md\. Run `curl .*/cloud/setup\.sh")
        self.assertIn("# Cloud Rules", self.rules())
        self.set_up()                                                # the AI repairs it: the note is gone
        self.assertNotIn("did not arrive", self.rules())
        shutil.rmtree(self.home / ".ai-core")
        self.set_up(self.home.parent / "nowhere")
        self.assertIn("did not arrive on this machine: all of them. Run", self.rules())
        self.assertFalse(any((self.home / ".ai-core").rglob("*.part")))
        (half / "hooks/core_state.py").unlink()
        (self.home / ".claude/settings.json").unlink()
        self.set_up(half)
        self.assertFalse((self.home / ".claude/settings.json").exists())   # no hook without its script

    def test_a_pc_is_left_alone(self):
        if os.name == "nt" or os.getuid():
            self.assertIn("nothing done", self.set_up(CLAUDE_CODE_REMOTE=""))
            self.assertFalse((self.home / ".claude").exists())
        (self.home / ".ai-core/.git").mkdir(parents=True)            # the core as a repository: a PC, whatever else is said
        self.assertIn("nothing done", self.set_up())
        self.assertFalse((self.home / ".claude").exists())

    def test_the_lines_to_paste_start_a_session_without_a_network_too(self):
        lines = re.search(r"```bash\n(#!/bin/bash\n.*?)```", (CORE / "README.md").read_text(encoding="utf-8"), re.S).group(1)
        self.assertIn("ThanawatSSS/ai-core/main/cloud/setup.sh", lines)
        done = self.run_lines(lines, https_proxy="http://127.0.0.1:9", HTTPS_PROXY="http://127.0.0.1:9", CLAUDE_CODE_REMOTE="true")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("did not arrive on this cloud machine", self.rules())
        self.set_up()
        self.assertNotIn("did not arrive", self.rules())


class UsageReport(unittest.TestCase):
    def test_a_call_costs_what_the_price_list_says(self):
        call = dict(model="claude-opus-5-6", fresh=1e6, write5=1e6, write60=1e6, read=1e6, output=1e6, cost=None)
        self.assertEqual([round(x, 6) for x in usage_report.parts(call)], [4, 13, .2, 20])
        small = dict(model="claude-haiku-5-5", fresh=1e5, write5=0, write60=0, read=0, output=0, cost=None)
        self.assertAlmostEqual(usage_report.parts(small)[0], .01)
        self.assertAlmostEqual(usage_report.parts({**small, "fresh": 2e5})[0], .1)
        self.assertEqual(usage_report.parts({**small, "model": "opencode/x", "cost": 1.5}), (1.5, 0, 0, 0))
        self.assertEqual([usage_report.parts({**call, "model": f"claude-opus-4-{n}"})[3] for n in ("5-20251101", "1-20250805", "20250514")], [25, 75, 75])

    def test_a_call_written_in_several_lines_counts_once(self):
        with tempfile.TemporaryDirectory() as home:
            f = pathlib.Path(home) / ".claude/projects/p/s.jsonl"
            f.parent.mkdir(parents=True)
            row = lambda out, text: json.dumps({"type": "assistant", "timestamp": "2026-12-29T00:00:00.000Z", "effort": "high", "message": {
                "id": "m1", "model": "claude-opus-5-6", "content": [{"type": "text", "text": text}], "usage": {
                    "input_tokens": 1, "cache_creation_input_tokens": 7, "cache_read_input_tokens": 5, "output_tokens": out}}}, separators=(",", ":"))
            f.write_text(row(3, "a") + "\n" + row(9, "b") + "\n", encoding="utf-8")
            usage_report.HOME, before = pathlib.Path(home), usage_report.HOME
            self.addCleanup(setattr, usage_report, "HOME", before)
            calls, _ = usage_report.read_claude(str(f))
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][8:13], (1, 7, 0, 5, 9))

    def report(self, home, *args):
        return subprocess.run([sys.executable, str(home / "core/tools/usage_report.py"), "--days", "40000", *args], capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "USERPROFILE": str(home), "HOME": str(home)})

    def test_what_the_first_bug_hunt_found_stays_repaired(self):
        """2026-12-29: helpers only, wildcards, broken values, a shortened log and a damaged cache."""
        call = lambda i, read: json.dumps({"type": "assistant", "timestamp": "2026-12-29T00:00:00.000Z", "message": {"id": i, "model": "claude-opus-5-6", "usage": {
            "input_tokens": 1, "cache_read_input_tokens": read, "output_tokens": 2}}})                 # with spaces, as another program writes it
        with tempfile.TemporaryDirectory() as box:
            home = pathlib.Path(box)
            (home / "core/tools").mkdir(parents=True)
            (home / "core/tools/usage_report.py").write_bytes((CORE / "tools/usage_report.py").read_bytes())
            helper = home / ".claude/projects/my_shop/s1/subagents/a.jsonl"
            helper.parent.mkdir(parents=True)
            helper.write_text(call("m1", 500_000) + "\n[1, 2]\n" + call("m2", "many") + "\n" + '{"type":"assistant","message":{"usage":7}}\n')
            done = self.report(home)
            self.assertEqual((done.returncode, done.stderr), (0, ""))
            self.assertIn("2 calls", done.stdout)
            self.assertIn("No calls", self.report(home, "--project", "my%shop").stderr)
            helper.write_text(call("m1", 500_000) + "\n")
            self.assertIn("1 calls", self.report(home).stdout)
            cache = home / "core/.cache/usage.sqlite3"
            cache.write_bytes(cache.read_bytes()[:3000])
            self.assertIn("1 calls", self.report(home).stdout)
            self.assertIn("--since takes", self.report(home, "--since", "").stderr)


class Workers(unittest.TestCase):
    def test_a_tool_that_is_not_there_leaves_a_note(self):
        with tempfile.TemporaryDirectory() as box:
            pathlib.Path(box, "BRIEF.md").write_text("x")
            job = {"name": "../../out", "tool": "agy", "model": "m", "folder": box}
            pathlib.Path(box, "jobs.json").write_text(json.dumps([job]), encoding="utf-8-sig")
            done = subprocess.run([sys.executable, str(CORE / "tools/headless.py"), str(pathlib.Path(box, "jobs.json"))], capture_output=True, text=True, env={**os.environ, "PATH": ""})
            self.assertEqual((done.returncode, done.stderr), (1, ""))
            self.assertIn("could not start", json.loads(pathlib.Path(box, ".headless/-out.json").read_text(encoding="utf-8"))["state"])
    def test_what_a_worker_took_is_read_from_the_events_of_both_tools(self):
        note = headless.Note()
        note.hear({"event": "result", "result": {"response": "done", "usage": {"input_tokens": 5, "cache_read_tokens": 7}}})
        self.assertEqual((note.tokens["input_tokens"], note.tokens["cache_read_tokens"], note.last), (5, 7, "done"))
        note = headless.Note()
        for _ in range(2):
            note.hear({"type": "step", "part": {"cost": .5, "tokens": {"input": 2, "cache": {"read": 3}}}})
        self.assertEqual((note.dollars, note.tokens["input"], note.tokens["cache read"]), (1.0, 4, 6))

    def test_a_fourth_session_of_a_tool_waits_for_the_user(self):
        with tempfile.TemporaryDirectory() as box:
            (pathlib.Path(box) / "BRIEF.md").write_text("x")
            jobs = pathlib.Path(box) / "jobs.json"
            jobs.write_text(json.dumps([{"tool": "agy", "model": "none", "folder": box}] * 4))
            done = subprocess.run([sys.executable, str(CORE / "tools/headless.py"), str(jobs)], capture_output=True, text=True)
        self.assertIn("ask the user first", done.stderr)

    def test_a_finding_counts_once_another_hunter_repeated_it(self):
        with tempfile.TemporaryDirectory() as box:
            root = pathlib.Path(box)
            (root / "target").mkdir()
            (root / "target/a.py").write_text("pass")
            run = lambda *a: subprocess.run([sys.executable, str(CORE / "tools/hunt.py"), *a], capture_output=True, text=True, encoding="utf-8")
            made = run("new", str(root / "h"), "--target", str(root / "target"), "--hunters", "agy:m:1", "opencode:p/m:2", "--about", "a thing")
            self.assertEqual(made.returncode, 0, made.stderr)
            jobs = json.loads((root / "h/jobs.json").read_text())
            self.assertEqual([(j["tool"], j["model"]) for j in jobs], [("agy", "m"), ("opencode", "p/m"), ("opencode", "p/m")])
            self.assertEqual(len({(root / "h" / j["brief"]).read_text().split("START HERE")[1][:60] for j in jobs}), 3)      # three ways in
            for name, check in (("h1-1", "REPEATED\nyes"), ("h1-2", "NOT REPEATED"), ("h2-1", None)):
                (root / f"h/board/{name}.md").write_text(f"# {name} breaks\nseverity: high\n")
                if check:
                    (root / f"h/board/{name}.check.md").write_text(check, encoding="utf-8")
            piles = hunt.read_board(root / "h")
        self.assertEqual({k: [r[0] for r in v] for k, v in piles.items()}, {"CONFIRMED": ["h1-1.md"], "DISPUTED": ["h1-2.md"], "UNCHECKED": ["h2-1.md"]})


if __name__ == "__main__":
    unittest.main()
