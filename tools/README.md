# Tools: made once, called ever after

Look here before making something by hand (Rule 8). A tool belongs here when more than one project can use it; one that serves a single project stays in that project's `scripts/` or its skill.

| Tool | Makes | Call | Checked by |
|---|---|---|---|
| `usage_report.py` | where the tokens of Claude Code, Codex and OpenCode went on this PC: model, size of the context, effort, project, what tools brought in, what earlier fresh starts would have saved | `python ~/.ai-core/tools/usage_report.py [--days 7] [--project name] [--session id] [--since "2026-12-29 07:00"]` | `tests/test_core.py`; against Claude Code's own cost records (63 logs of the owner): the middle reading is 96%, since it cannot see the few calls that are not logged |
| `headless.py` | runs workers of other AI tools (Antigravity, OpenCode) without a window, side by side, each in its folder with a limit in minutes or dollars, and notes tokens, price and last words | `python ~/.ai-core/tools/headless.py --tool agy --model <name> --folder <folder> --brief BRIEF.md --minutes 30`, or a `jobs.json` with several | `tests/test_core.py`; real runs of both tools on 2026-12-29 |
| `hunt.py` | sets up a bug hunt (a copy and another way in for each hunter, one shared board) and sorts its findings into confirmed, disputed and unchecked | `python ~/.ai-core/tools/hunt.py new <folder> --target <folder> --hunters agy:gemini-helium-high:3 --about "..."`, then `hunt.py board <folder>` | `tests/test_core.py` |

A new tool: parameters for everything a later job may want to change, one command, a check of its own result that says when it is wrong, one row here.
