---
name: cross-agent-delegate
description: Generate Mode 1 scoped worker prompts and ingest 20-line handoff reports across separate AI tools (Claude, Antigravity, OpenCode).
---

# Cross-Agent Delegate (Mode 1)

Use when coordinating work manually across **separate AI tools** (e.g., Main Chat in Claude/Gemini generating a scoped task for a Worker in Antigravity, OpenCode, Aetox, or Freebuff).

## 1. Generating a Worker Prompt
Keep the prompt self-contained and anchored to disk:
- **Context Anchor:** Instruct worker to read `./AGENTS.md` and `./.context/PROJECT_STATE.md` first (Disk Is Source of Truth).
- **Exact Scope:** Target files, concrete objective, non-goals, and verification command(s).
- **Mandatory Rules:** Read-Before-Edit, 2-Strike Circuit Breaker, update `.context/PROJECT_STATE.md` only if designated as the active writer for this step.
- **Mandatory Return Contract:** Instruct worker to end with ONLY a compact `[HANDOFF REPORT]` (max 20 lines, zero raw logs) so the user can paste it cleanly back to Main.

## 2. Worker Return Format (<=20 Lines)
```text
[HANDOFF REPORT]
Worker: <tool name>
Task: <1 line>
Files Changed: <exact paths>
Summary of Changes:
- <bullet>
Verification: <command -> pass/fail>
State Synced: <yes/no -> .context/PROJECT_STATE.md>
Open Issues / Next Step: <1-2 lines>
```

## 3. Ingesting Back in Main Chat
- Accept ONLY the `[HANDOFF REPORT]` (do not ask user to paste full terminal logs).
- Re-anchor to disk if architectural decisions depend on exact file contents.
