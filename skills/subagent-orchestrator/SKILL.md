---
name: subagent-orchestrator
description: Orchestrate Mode 2 internal sub-agents with Single-Writer PROJECT_STATE.md and 20-line handoff reports (not general swarm fan-out).
---

# Sub-Agent Orchestrator (Mode 2)

Use when acting as the **Main Orchestrator** delegating scoped tasks to internal sub-agents (Explorer, Debugger, Builder) while protecting main-thread context.

## Guardrails
1. **Tool Approval First:** Respect host tool approval rules (e.g., in Claude Code, propose plan + model/effort from `~/.agents/pstack-models.md` before parallel fan-out).
2. **Single-Writer Rule:** Sub-agents are strictly **READ-ONLY** on `.context/PROJECT_STATE.md`. Only the Main Orchestrator writes to it after verifying results.
3. **Scoped Brief:** Give each sub-agent exact target files/paths, clear success criteria, and an explicit ban on pasting raw logs.

## Required Sub-Agent Output Format (`[HANDOFF REPORT]` <=20 Lines)
```text
[HANDOFF REPORT]
Role: Explorer | Debugger | Builder
Scope: <task in 1 line>
Files Read/Changed: <exact paths>
Verified Findings / Changes:
- <bullet 1>
- <bullet 2>
Checks Run: <command -> pass/fail>
Blockers / Risks: <none or 1-2 lines>
Recommended Next Step: <1 line>
```

## Main Orchestrator Synthesis
1. Verify critical claims against disk if anything looks ambiguous.
2. Update `.context/PROJECT_STATE.md` (keep <=150 lines; drop resolved errors).
3. Never paste raw sub-agent transcripts into `PROJECT_STATE.md`.
