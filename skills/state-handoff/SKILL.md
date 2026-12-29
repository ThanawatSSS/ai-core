---
name: state-handoff
description: Update .context/PROJECT_STATE.md (max 150 lines), emit 20-line [HANDOFF REPORT], and prepare a clean session break when steps are fixed, work goes in circles or context is stale (not generic chat handoff).
---

# State Handoff & Clean Break

Use to maintain `./.context/PROJECT_STATE.md` as a clean living state and prepare **Clean Session Breaks** when the next work has its steps fixed, when it goes in circles, when errors come from stale context, or when creativity/quality starts narrowing (Modes 1, 2, 3).

## 1. Sync Rules for `.context/PROJECT_STATE.md`
- **Hard Cap:** Strictly **<=150 lines**.
- **Whitelist ONLY:** Active goal, verified architecture or creative/media locks (voice clock, approved scenes/takes; size, palette and look are in the sheet), current WIP on disk, latest verified check/render result, active blockers, exact next step.
- **Blacklist (Drop Immediately):** Resolved errors, raw command outputs, speculative ideas, chat history. A failed attempt becomes one line in `./.context/TRIED.md` (from `~/.ai-core/templates/`, <=100 lines): approach -> result in numbers, why, and when a new try is worth it.
- **Single-Writer Check:** If running as a Mode 2 sub-agent, DO NOT edit `PROJECT_STATE.md` or `TRIED.md`; emit `[HANDOFF REPORT]` instead.

## 2. Clean Break Protocol (Steps Fixed, Going in Circles, Stale Context, or Tunnel Vision)
1. Sync `./.context/PROJECT_STATE.md` against actual files on disk, and add the lines for `TRIED.md`.
2. Emit a compact `[HANDOFF REPORT]` (<=20 lines) plus a 1-line starter prompt for the fresh session:
   `Read AGENTS.md and .context/PROJECT_STATE.md, then continue from Section 5 (Next Exact Step).`
3. For creative/design/video resets, keep only the goal and locked constraints so the fresh session explores freely without stale narrow bias.
4. Say in one line why a fresh session fits now. The user may keep the long chat; then carry on from the synced state.
