---
name: deep-scout
description: Run read-only codebase discovery (files, imports, callers, git log) for Brownfield bootstrap or pre-edit scouting (not PROJECT_INTELLIGENCE or web research).
---

# Deep Scout (Read-Only Discovery & Read-Before-Edit)

Use for **Rule 0 Case B (Brownfield Bootstrap)** or **Rule 2 (Read-Before-Edit)** when inspecting >3 files before making changes.

## Procedure (Strict Read-Only — Zero Code Edits)
1. **Structure & Manifests:** Inspect top-level tree, package/build manifests (`package.json`, `pyproject.toml`, `Cargo.toml`, etc.), and existing `AGENTS.md` / `README.md`.
2. **Recent Momentum:** Read latest 10 git commits (`git log -n 10 --oneline`) and `git status --short`.
3. **Target Dependency Graph:** For any target file to be modified, read the full file + its direct imports, shared types/interfaces, and callers.
4. **Output:**
   - If running **Brownfield Bootstrap (Case B)**: Generate `./AGENTS.md` (project-specific only) and `./.context/PROJECT_STATE.md` (<=150 lines) from `~/.ai-core/templates/`, then output a 5-line summary before editing code.
   - If running as a **Sub-Agent / Scout**: Return ONLY a compact `[HANDOFF REPORT]` (<=20 lines) with exact file paths, symbol signatures, and risks.
