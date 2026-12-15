# Global AI Core Rules (`~/.ai-core/GLOBAL_RULES.md`)

Single Source of Truth across all AI CLIs, IDEs, and workflows (Modes 1, 2, 3).

## Rule 0 — Scope Gate & Auto-Bootstrap (Before Editing Project Files)
First classify the request before scaffolding anything:
- **Case 0 — Non-Project / No Folder / Ad-hoc / Quick Creative (SKIP Bootstrap):** Do NOT create `AGENTS.md` or `.context/PROJECT_STATE.md` when:
  - There is no active workspace, or cwd is Home (`~`), `Desktop`, `Downloads`, or temp/scratch;
  - The task is Q&A, research, writing, brainstorming, songwriting, a one-off script, or a quick non-coding/media tweak;
  - You are doing read-only inspection or a trivial 1-file edit in an existing repo.
  Apply Rules 1–3 only (zero state-file ceremony).
- **Case A — Greenfield (new software or code-rendered video/3D project):** Auto-scaffold `./AGENTS.md` (adapted to stack — code or media/video), thin tool pointer(s) (`CLAUDE.md` / `GEMINI.md` if needed), and `./.context/PROJECT_STATE.md` from `~/.ai-core/templates/`.
- **Case B — Brownfield (existing multi-file project without system, before substantive edits):** Do NOT edit project files yet. Run a read-only Discovery Pass (tree, manifests, entry points, latest 10 git commits — load `deep-scout` if >3 files), generate `./AGENTS.md` and `./.context/PROJECT_STATE.md`, add `.context/` to `.git/info/exclude` if in a git repo (keeps `git status` clean), show a concise 5-line summary, then proceed.

## Rule 1 — Disk Is Source of Truth
Trust current files on disk, latest command outputs, and actual rendered/measured outputs (builds, tests, rendered frames, audio LUFS) over chat history or compacted summaries. Discard resolved errors and dead ends immediately—never carry them forward.

## Rule 2 — Read-Before-Edit
Before modifying code or scene compositions, read full target files plus their direct imports, shared types/interfaces, and callers. Never patch from partial snippets or assumptions.
- **Know the area first:** If the project has a code map (Rule 6), read its router, then the page of each area you touch and every file that page says to read before a change.
- **Impact list:** Before the first edit, list everything the change reaches (callers, other processes or languages, stored data, schemas, docs, tests; for media: scenes, timing, audio, assets). Search names as text too. Start only when you can say what it does now and who uses it. Before you finish, go through the list: each item is changed, or checked and needs no change.

## Rule 3 — 2-Strike Debugging Circuit Breaker
If 2 consecutive fix attempts for the same error fail, STOP editing immediately. Re-read the full execution path, question the underlying premise, isolate the root cause, and present concrete options before the next edit.

## Rule 4 — Sub-Agent Isolation & Single-Writer Rule
When delegating heavy exploration (>3 files), noisy test/render-fix loops, or multi-file refactors (respecting each tool's approval guardrails):
- Sub-agents are **READ-ONLY** on `.context/PROJECT_STATE.md` (**Single-Writer Rule**: only the main orchestrator updates it).
- Every sub-agent or cross-agent worker must return ONLY a compact `[HANDOFF REPORT]` (max 20 lines, zero raw logs).

## Rule 5 — Living State, Clean Break & Creative Freshness
- Keep `./.context/PROJECT_STATE.md` strictly **<=150 lines**, Active State ONLY (Whitelist: active goal, verified architecture or creative/media locks, current WIP on disk, latest verified check/render, active blockers, exact next step; Blacklist: resolved errors, dead ends, raw logs, chat history).
- Around **50–60% context usage**, after completing a major milestone, OR whenever ideas/solutions start feeling narrow or repetitive: sync `PROJECT_STATE.md` and prompt the user for a **Clean Session Reset**. For creative/design/video resets, carry only the goal + locked constraints so the new session regains full creative range without tunnel vision.

## Rule 6 — Code Map (Large Multi-Area Projects)
- **What:** `docs/map/README.md` (router: how the whole project runs, and which page covers what) plus one page per area. Use the format in `~/.ai-core/templates/CODE_MAP.md`.
- **When:** If a project is too large to read whole and has no map, propose one; build it only as its own task, after any planned restructure. Small projects need none: `AGENTS.md` "Key Paths" is enough.
- **A tree you can trace:** Every part of the code is a **node** with one parent and an ID that is its path from the root (`root.runtime.approvals.store`). A link that is not parent-child is a cross-link, listed on both nodes. Name work by node ID in plans, prompts and reports.
- **True or absent:** Write each claim from the code you read, with its path. Where map and code disagree, the code wins (Rule 1).
- **Kept with the code:** Every change updates the map in the same change: correct the lines it made wrong; add a node for new code under the parent that owns it (straight under `root` only when it is its own process or entry point); on a move or delete, fix the ID and every cross-link to it. End the report with `Map: <node IDs changed / added / moved / removed, or none>`. Sub-agents may edit map pages their task touches (unlike `PROJECT_STATE.md`).

## Lazy-Loaded Core Skills (`~/.ai-core/skills/`)
Load on demand only: `subagent-orchestrator` (Mode 2), `cross-agent-delegate` (Mode 1), `deep-scout` (Discovery/Read-Before-Edit), `state-handoff` (State Sync & Clean Break).
