# Global AI Core Rules (`~/.ai-core/GLOBAL_RULES.md`)

Single Source of Truth across all AI CLIs, IDEs, and workflows (Modes 1, 2, 3).

## Rule 0 — Find the Brief, Then Start
- **Nearest source wins:** the request (for this job only; where it departs from the sheet, that is meant), then the sheet (`AGENTS.md`) of the work's folder and those above it (open them yourself), then finished pieces beside it, then your own guess. When changing a piece, the piece itself comes before any sheet. A sheet about other work does not count.
- **Start, do not interview:** say in one line what you took the job to be, with the choices you made (use, look, size, how much), and start. Ask one question only when a wrong guess would cost hours or cannot be undone.
- **No files besides the work** for a question, a one-off, a trial ("I want to see ...") or a change, with or without a sheet. Before changing a file that is not in git, copy it beside itself.
- **A sheet** (`AGENTS.md`, by `project-setup`) when the user says what a folder is for, adds a channel or series, starts software that will be kept, or agrees to keep the style of an accepted piece; offer that when more of the same is coming. `./.context/PROJECT_STATE.md` only for work over several sessions; in a git repo add `.context/` to `.git/info/exclude` (a project worked on in the cloud keeps two of its files in git: `state-handoff`). Templates: `~/.ai-core/templates/`.
- **Case B — existing code project without a sheet, before a change across several files:** read-only discovery first (tree, manifests, entry points, latest 10 commits; `deep-scout` if >3 files), then sheet and state, a 5-line summary, then go on.

## Rule 1 — Disk Is Source of Truth
Trust current files on disk, latest command outputs, and actual rendered/measured outputs (builds, tests, rendered frames, audio LUFS) over chat history or compacted summaries. Discard resolved errors immediately; a dead end becomes one line in `./.context/TRIED.md` (Rule 5).

## Rule 2 — Read-Before-Edit
Before modifying code or scene compositions, read full target files plus their direct imports, shared types/interfaces, and callers. Never patch from partial snippets or assumptions.
- **Know the area first:** If the project has a code map (Rule 6), read its router, then the page of each area you touch and every file that page says to read before a change.
- **Impact list:** Before the first edit, list everything the change reaches (callers, other processes or languages, stored data, schemas, docs, tests; for media: scenes, timing, audio, assets). Search names as text too. Start only when you can say what it does now and who uses it. Before you finish, go through the list: each item is changed, or checked and needs no change.

## Rule 3 — 2-Strike Debugging Circuit Breaker
If 2 consecutive fix attempts for the same error fail, STOP editing immediately. Put both in `TRIED.md`, ask the adviser (Rule 4), re-read the full execution path, question the underlying premise, isolate the root cause, and present concrete options before the next edit.

## Rule 4 — Sub-Agent Isolation & Single-Writer Rule
When delegating heavy exploration (>3 files), noisy test/render-fix loops, or multi-file refactors (respecting each tool's approval guardrails):
- Sub-agents are **READ-ONLY** on `.context/PROJECT_STATE.md` and `TRIED.md` (**Single-Writer Rule**: only the main orchestrator updates them). So are parallel chats on one project: its main chat writes, the others report in their pull request or last message.
- Every sub-agent or cross-agent worker must return ONLY a compact `[HANDOFF REPORT]` (max 20 lines, zero raw logs).
- **Fresh worker per task,** up to two sub-agents at a time; for more, tell the user the number and wait for the yes. Each has a time box and the `TRIED.md` lines on its area. After its second failure the main agent or a stronger model takes over.
- **Headless sessions of other tools** (Antigravity, OpenCode, ...) are outside that limit: two or three per tool when the job needs them.
- **Testing is a job for workers,** not a role of its own. To hunt bugs or weak spots, load `bug-hunt`.
- **Adviser:** a read-only second opinion that knows what was tried (sub-agent `advisor` in Claude Code; elsewhere a fresh read-only agent told to follow `~/.ai-core/agents/advisor.md`). Ask it before large work and at the second strike; the user has approved that for good.

## Rule 5 — Living State, Clean Break & Creative Freshness
- Keep `./.context/PROJECT_STATE.md` strictly **<=150 lines**, Active State ONLY (Whitelist: active goal, verified architecture or creative/media locks, current WIP on disk, latest verified check/render, active blockers, exact next step; Blacklist: resolved errors, dead ends, raw logs, chat history).
- `./.context/TRIED.md` (**<=100 lines**, from `~/.ai-core/templates/`): one line per approach that was run, with its result in numbers and why. Read it before large work; delete what is no longer true.
- **One long chat or a fresh one:** work that improves or decides as it goes stays in its main chat, and auto-compact carries it. Sync `PROJECT_STATE.md` after every milestone. Propose a **Clean Session Reset** when the next work already has its steps fixed, when the work goes in circles, when errors come from stale context, or when ideas turn narrow. The choice is the user's. For creative/design/video resets, carry only the goal + locked constraints so the new session regains full creative range without tunnel vision.

## Rule 6 — Code Map (Large Multi-Area Projects)
- **What:** `docs/map/README.md` (router: how the whole project runs, and which page covers what) plus one page per area. Use the format in `~/.ai-core/templates/CODE_MAP.md`.
- **When:** If a project is too large to read whole and has no map, propose one; build it only as its own task, after any planned restructure. Small projects need none: `AGENTS.md` "Key Paths" is enough.
- **A tree you can trace:** Every part of the code is a **node** with one parent and an ID that is its path from the root (`root.runtime.approvals.store`). A link that is not parent-child is a cross-link, listed on both nodes. Name work by node ID in plans, prompts and reports.
- **True or absent:** Write each claim from the code you read, with its path. Where map and code disagree, the code wins (Rule 1).
- **Kept with the code:** Every change updates the map in the same change: correct the lines it made wrong; add a node for new code under the parent that owns it (straight under `root` only when it is its own process or entry point); on a move or delete, fix the ID and every cross-link to it. End the report with `Map: <node IDs changed / added / moved / removed, or none>`. Sub-agents may edit map pages their task touches (unlike `PROJECT_STATE.md`).

## Rule 7 — Measure, Then Keep or Undo
To improve something (speed, quality, size, cost), work unattended, or compare two ways of working: load `measured-loop`. One change, one measurement, keep it or undo it; stop at the goal, the ceiling or the budget. What work cost: `python ~/.ai-core/tools/usage_report.py --since "<start>"`.

## Rule 8 — Build the Tool Once
First look for a tool that already makes it: the project's scripts, `~/.ai-core/tools/README.md`, a connected app (MCP). What is made a second time, or must come out the same every time, becomes a tool with parameters and its own check; later runs call it.

## Lazy-Loaded Core Skills (`~/.ai-core/skills/`)
Load on demand only: `project-setup` (Rule 0, before writing or changing a sheet), `measured-loop` (Rule 7), `bug-hunt` (testing by several small models), `frontend-craft` (anything a person sees or operates), `subagent-orchestrator` (Mode 2), `cross-agent-delegate` (Mode 1), `deep-scout` (Discovery/Read-Before-Edit), `state-handoff` (State Sync, Clean Break, a project's state in git for the cloud).
