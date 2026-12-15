# Project Rules (`AGENTS.md`)

> Fallback: If global rules were not pre-loaded (e.g., Freebuff, dsh), read `~/.ai-core/GLOBAL_RULES.md` before editing any project files.

## Project Overview
- **Name:** <project-name>
- **Type:** <software | video/motion-graphics | 3D/render | hybrid>
- **Purpose:** <1-2 lines>
- **Primary Stack:** <languages / frameworks / HyperFrames / FFmpeg / runtime>

## Architecture & Key Paths
- Entry points / root composition: `<paths>`
- Core modules / scenes / assets: `<paths>`
- State file: `./.context/PROJECT_STATE.md` (Living State, <=150 lines)

## Commands (Verified)
- Install / Setup: `<cmd>`
- Dev / Preview: `<cmd>`
- Test / Check (`hyperframes check --json` for video): `<cmd>`
- Lint / Typecheck / Build / Render: `<cmd>`

## Project Conventions & Constraints
- Coding or Creative Locks (aspect ratio, FPS, fonts, loudness/LUFS, naming): `<concise bullets>`
- Do-not-touch / generated / approved assets: `<paths>`
- External services / secrets handling: `<rules>`
