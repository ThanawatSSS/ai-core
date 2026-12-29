---
name: state-handoff
description: Update .context/PROJECT_STATE.md (max 150 lines), emit 20-line [HANDOFF REPORT], prepare a clean session break when steps are fixed, work goes in circles or context is stale, or put a project's state into git because it is to be worked on in the cloud (not generic chat handoff).
---

# State Handoff & Clean Break

Use to maintain `./.context/PROJECT_STATE.md` as a clean living state and prepare **Clean Session Breaks** when the next work has its steps fixed, when it goes in circles, when errors come from stale context, or when creativity/quality starts narrowing (Modes 1, 2, 3).

## 1. Sync Rules for `.context/PROJECT_STATE.md`
- **Hard Cap:** Strictly **<=150 lines**.
- **Whitelist ONLY:** Active goal, verified architecture or creative/media locks (voice clock, approved scenes/takes; size, palette and look are in the sheet), current WIP on disk, latest verified check/render result, active blockers, exact next step.
- **Blacklist (Drop Immediately):** Resolved errors, raw command outputs, speculative ideas, chat history. A failed attempt becomes one line in `./.context/TRIED.md` (from `~/.ai-core/templates/`, <=100 lines): approach -> result in numbers, why, and when a new try is worth it.
- **Single-Writer Check:** If running as a Mode 2 sub-agent, or as one of several chats on this project, DO NOT edit `PROJECT_STATE.md` or `TRIED.md`; emit `[HANDOFF REPORT]` instead.

## 2. Clean Break Protocol (Steps Fixed, Going in Circles, Stale Context, or Tunnel Vision)
1. Sync `./.context/PROJECT_STATE.md` against actual files on disk, and add the lines for `TRIED.md`.
2. Emit a compact `[HANDOFF REPORT]` (<=20 lines) plus a 1-line starter prompt for the fresh session:
   `Read AGENTS.md and .context/PROJECT_STATE.md, then continue from Section 5 (Next Exact Step).`
3. For creative/design/video resets, keep only the goal and locked constraints so the fresh session explores freely without stale narrow bias.
4. Say in one line why a fresh session fits now. The user may keep the long chat; then carry on from the synced state.

## 3. A Project That Is Worked On in the Cloud
A cloud session sees only what is in git. When the user says this project goes to the cloud, or a chat of it is about to move there, do this on the PC, on the branch the cloud chat starts from (project by project; the others stay as they are):
1. **Private repository only:** `gh api 'repos/{owner}/{repo}' --jq .visibility` says `private`. Anything else, an error too, counts as public: both files stay as they are, out of git, and what the cloud chat has to know goes into its order. Where a website is published straight from the repository's root, keep `.context` out of the upload (`.vercelignore` or the like) and check after the first deploy that `/.context/PROJECT_STATE.md` is not served.
2. Read both files as a stranger on another machine: move keys, passwords and customers' data to `.context/PRIVATE.md`, which stays on the PC, make paths relative to the repository, and mark what exists only on the PC.
3. Put these lines into the project's `.gitignore` (they also undo a `.context/` line in `.git/info/exclude`), commit it with the two files, push. The rest of `.context/` stays out of git.
   ```text
   !.context/
   .context/*
   !.context/PROJECT_STATE.md
   !.context/TRIED.md
   ```
4. From then on commit them with the work they describe, and pull before going on in another place.
5. One writer: the project's main chat. When two branches changed them after all, rewrite the state from what is on disk and keep the `TRIED.md` lines of both.
