"""python -m unittest discover -s tests   (in ~/.ai-core; standard library only)"""
import json
import os
import pathlib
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
