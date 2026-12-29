---
name: measured-loop
description: Improve one measurable thing in rounds (speed, quality, size, cost, a render against its reference), work unattended toward a number, or compare models, prompts, skills or ways of working by result and usage.
---

# Measured Loop

One change, one measurement, keep it or undo it. The number decides, not how good the change looks.

1. **Open the run file.** Copy `~/.ai-core/templates/LOOP.md` to `./.context/loops/<name>.md`, read `./.context/TRIED.md`, and fill every field. Ask the user, in one message, for what only they know: the target and the budget.
   Done when no field is empty or guessed.
2. **Prove the measure.** One command prints the number. Run it three times on the same state: the spread is the noise. Run it on a case known to be worse: it comes out worse. Mend the command until both hold, then leave it alone for the whole loop.
3. **See where it goes.** Profile, or compare part by part, and rank the causes by size.
4. **Run a round** on the largest cause left: write the change and the number you expect, make that one change, measure, check what must stay true.
   - Better by more than the noise and all green: keep it (a commit where the project uses git).
   - Anything else: undo all of it.
   - Fill in the row either way, then look at the stop line.
5. **After three rounds in a row undone,** ask the adviser once, then change the kind of approach instead of its details.
6. **Stop** at the first condition that holds. Report start -> end, rounds kept and undone, what it cost (`python ~/.ai-core/tools/usage_report.py --since "<started>"`) and the best idea left. Each lesson becomes one line in `TRIED.md`.

The user can keep the rounds going in Claude Code by typing `/goal <condition your own output shows> or stop after <N> turns`.

## What to measure

| Work | Number |
|---|---|
| Code | tests passed; milliseconds (the middle of N runs); memory; size |
| Web page | layout, contrast and overflow findings (Boom `web_inspect`) |
| Picture or 3D against a reference | Boom `reference_match`; contacts and gaps (`blender_inspect`) |
| Video | `npx hyperframes check --json`; distance of each cue from its word in milliseconds |
| Sound | LUFS, true peak, silences (FFmpeg `ebur128`, `silencedetect`) |
| Text, design, an idea | a blind judge: a fresh read-only agent scores unlabelled candidates by criteria written before the first round |
| A way of working | the score of its result, minutes, dollars at list price |

## Comparing two ways of working

Same job, a fresh folder and a fresh session for every run, at least three runs each, in mixed order. The new way wins when its score rises by more than equal runs differ, or when the score is equal and time or cost falls by a fifth. Test again when a new model comes: help written for an older model can hold a newer one back.
