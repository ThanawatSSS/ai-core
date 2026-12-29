---
name: bug-hunt
description: Find bugs or weak spots with several small, cheap models at once - different starting points, one shared board, every finding repeated by another hunter, disputes settled by a stronger model.
---

# Bug Hunt

Many small models that start in different places find more, and sooner, than one large model reading alone. They also report more that is not true, so **a finding counts only once another hunter has repeated it.**

## Set up
`python ~/.ai-core/tools/hunt.py new <folder> --target <folder> --hunters <tool:model:count> ... --about "<what it is, how it is run>"` does steps 1 to 3 and writes the briefs; `headless.py` starts them; `hunt.py board <folder>` sorts the board.

1. **Freeze the target:** one commit or a copy of the files, so that every hunter sees the same thing. Each hunter works in a folder of its own.
2. **Make the board:** `./.context/hunts/<name>/`, one file per finding, `<hunter>-<n>.md`; its check goes beside it as `<hunter>-<n>.check.md`. One writer per file, all readers of all.
3. **Give each hunter another way in.** Choose as many as there are hunters: the user's main path; the edges of every input (empty, huge, Thai, emoji, negative); state (back, reload, twice at once, a second window, an ended session); what happens when a step fails or is slow; rights and secrets; what changed last (`git log`); what the documents promise against what happens; time and memory.
4. **Pick the models:** cheap ones that can run code, at least two families, so that they do not share a blind spot. When it matters, add one large model with no way in of its own: in the owner's trial it found far fewer, and three that no small one saw. Two or three headless sessions per tool need no approval (`~/.ai-core/tools/headless.py`); for ten at once, tell the user the number and wait for the yes.

## A hunter's brief
```text
START HERE  <its way in>; leave it only when it is used up
FINDING     only what you made happen. Read the board first: the same cause is not a new finding.
            Write: title / steps or command from a clean start / expected, and where that is promised / seen, with the output / severity
THEN CHECK  when your way in is used up: take one finding of another hunter that has no check file and follow its steps, nothing else.
            Write: REPEATED or NOT REPEATED, and what you saw
TIME BOX    <minutes>; the product stays as it is, you repair nothing
```

## Settle
- **Repeated:** confirmed.
- **Not repeated:** a dispute. Sum up both sides in ten lines and give it, alone, to one worker on a stronger model. It answers BUG, NOT A BUG, or UNCLEAR with what is missing.
- **Unchecked at the end:** the main agent repeats it or says so. It is never reported as a bug.

The main agent merges findings with one cause, orders them by severity and carries them into the next round of `measured-loop`: bugs left is the number, and each repaired bug leaves a test. The user hears confirmed, disputed and settled, unchecked, and what it cost.
