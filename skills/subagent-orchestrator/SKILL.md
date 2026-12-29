---
name: subagent-orchestrator
description: Orchestrate Mode 2 internal sub-agents - a fresh worker per task, its brief and time box, 20-line handoff reports, and what happens when one fails (not general swarm fan-out).
---

# Sub-Agent Orchestrator (Mode 2)

Use when acting as the **Main Orchestrator**: you split the work, decide and sum up; workers (Explorer, Debugger, Builder, Tester) do it in a context of their own. That context is also the cheaper place: in the owner's own test one call of a worker cost less than half of one in a long main session (`~/.ai-core/results/`). A Tester that hunts for bugs works by `bug-hunt`.

## Before the first worker
1. **Approval:** up to two workers at a time need none. For more, propose number, role, model and effort (in Claude Code from `~/.agents/pstack-models.md`) and wait for the yes. The read-only `advisor` never needs one.
2. **Single writer:** workers are strictly **READ-ONLY** on `.context/PROJECT_STATE.md` and `TRIED.md`; two workers never write the same file.
3. **Fresh worker per task.** Message a running worker only to correct that same task.

## The brief
A worker sees nothing of this conversation. A field you cannot fill means the task is not ready to hand out; a one-command task gets the same fields in one paragraph.
```text
GOAL       the result, in one sentence a stranger understands
FILES      may write: <paths>; read first: <paths>
KNOWN      decisions to keep, and the TRIED.md lines on this area
DONE WHEN  <checks, one per line, each with its command>
TIME BOX   <turns, minutes or dollars>; when it is used up, return what you have
RETURN     only the [HANDOFF REPORT], no raw logs
```

## The report (`[HANDOFF REPORT]`, <=20 lines)
```text
[HANDOFF REPORT]
Role: Explorer | Debugger | Builder | Tester
Scope: <task in 1 line>
Files Read/Changed: <exact paths>
Verified Findings / Changes:
- <bullet 1>
- <bullet 2>
Checks Run: <command -> pass/fail>
Tried: <approach -> result, one line each, or none>
Blockers / Risks: <none or 1-2 lines>
Recommended Next Step: <1 line>
```

## After a report
1. Check what you will build on against the disk: the diff, the output of the check.
2. A failed check goes back to the same worker once, with the failing output. A second failure ends it: take the task over, or give a stronger model a new brief that says what failed.
3. Update `.context/PROJECT_STATE.md` (<=150 lines) and move the "Tried" lines into `.context/TRIED.md`. Raw transcripts stay out of both.
