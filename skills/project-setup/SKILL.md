---
name: project-setup
description: Write the sheet (AGENTS.md) that says what a folder is for - a new project, a channel, client or series with its own style under a shared roof, or the style of an accepted piece kept for the next ones.
---

# Project Setup

The sheet is the brief that stays. Fill it from the user's words and from work that is already there, show it, and let them correct it: that is quicker for them than answering a form. Mark a guess with `?`. A field with nothing to say is left out, and a value stands in one place only.

## The sheet

Section "What this is for" of `AGENTS.md`, from `~/.ai-core/templates/AGENTS.md`:

- **Destination:** where it is used and by whom. It decides the rest: the same car is another job for a game, a film, a web page and a workshop.
- **Must be right:** what has to match a drawing, a measurement or a real product, or "free". This is not the look: a structure must be right in plain grey, a car in a film must look real without being true to the millimetre, a house for sale must be both.
- **Look:** in words, with the path of an accepted sample.
- **Moves:** no, camera only, or figures and how.
- **Stops at:** blockout, model, picture, film, or a file for whom. A blockout for AI video holds proportion, distances and the camera's path, and no surfaces.
- **Formats:** size, ratio, frame rate, units, file types, loudness.
- **Checks:** what gets measured at the end, and is not a value above already.

## Several styles under one roof

The roof's sheet holds what all share, and `Holds:` with one line per folder. A folder's sheet holds only what differs, with no reminder of what the roof says, and `Belongs to: ../AGENTS.md`. Both lines matter: most tools read sheets upward from the folder they were opened in and never downward. A new channel gets its folder, its sheet and its line on the roof. Figures, fonts, voices and colours of one channel stay in its folder.

## A style from finished work

Read it from the accepted piece as values, not adjectives: colours as hex, light, lens, proportions, edge radius, units; frame rate, shot length, type, captions, voice, loudness; for pages and text type, spacing, components, tone, length. Where piece and sheet differ, the accepted piece is the newer decision: say so and replace the old line in the sheet.

## Ways to make it

Where they exist, by path, since some are closed to a call by name: `~/.claude/skills/house-from-floorplans/SKILL.md` (plans to a house), `~/.claude/skills/cpp-photoreal-render/SKILL.md` (a shape to a realistic picture), `~/.claude/skills/hyperframes/SKILL.md` (film from code), `frontend-craft` (pages), `measured-loop` (until a number is reached).
