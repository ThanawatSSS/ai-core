---
name: state-handoff
description: Update .context/PROJECT_STATE.md (max 150 lines), emit 20-line [HANDOFF REPORT], and trigger 50-60% clean session breaks (not generic chat handoff).
---

# State Handoff & Clean Break

Use to maintain `./.context/PROJECT_STATE.md` as a clean living state and execute **Clean Session Breaks** around 50–60% context usage or when creativity/quality starts narrowing (Modes 1, 2, 3).

## 1. Sync Rules for `.context/PROJECT_STATE.md`
- **Hard Cap:** Strictly **<=150 lines**.
- **Whitelist ONLY:** Active goal, verified architecture or creative/media locks (aspect ratio, audio/voice clock, palette, approved scenes/takes), current WIP on disk, latest verified check/render result, active blockers, exact next step.
- **Blacklist (Drop Immediately):** Resolved errors, failed attempts/dead ends, raw command outputs, speculative ideas, chat history.
- **Single-Writer Check:** If running as a Mode 2 sub-agent, DO NOT edit `PROJECT_STATE.md`; emit `[HANDOFF REPORT]` instead.

## 2. Clean Break Protocol (~50–60% Context, Milestone Done, or Tunnel Vision)
1. Sync `./.context/PROJECT_STATE.md` against actual files on disk.
2. Emit a compact `[HANDOFF REPORT]` (<=20 lines) plus a 1-line starter prompt for the fresh session:
   `Read AGENTS.md and .context/PROJECT_STATE.md, then continue from Section 5 (Next Exact Step).`
3. For creative/design/video resets, keep only the goal and locked constraints so the fresh session explores freely without stale narrow bias.
4. Recommend starting a fresh session now to avoid context rot and compaction drift.
