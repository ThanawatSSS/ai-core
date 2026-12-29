"""Sets up a bug hunt and reads its board (skill bug-hunt).

  python hunt.py new D:/hunts/shop --target D:/shop --hunters agy:gemini-helium-high:3 opencode:opencode-go/deepseek-v4.1-flash:3 --about "what it is and how it is run"
  python headless.py D:/hunts/shop/jobs.json
  python hunt.py board D:/hunts/shop

Every hunter gets a copy of the target and another way in; findings and checks land in one shared folder, one writer per file.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys

STARTS = (
    "the main path of a user, from a clean start to the result, with ordinary and then with unusual input",
    "the edges of every input: empty, missing, huge, negative, wrong type, broken file, Thai text, emoji, spaces and long paths",
    "failure: a step that fails, is slow, is cut off half way, or finds no room, no rights or no network; what is left behind",
    "state and time: twice at once, two at the same moment, again after an end, across midnight and time zones, on changed files",
    "promise against fact: every sentence of the documents, comments and help texts, and what really happens",
    "numbers: every count, sum, share, price and unit that is shown, worked out again in another way",
    "rights and secrets: what gets read, written, started or shown that should not be",
    "size: ten thousand of what is normally ten; time, memory and output",
    "what the tests do not touch: read them first, then go where they never go",
    "the newest or the most tangled part of the code, line by line, each doubt turned into a run",
)
BRIEF = """You are hunter {name} in a bug hunt with others. Work alone in `{name}/target/` (your copy); the shared board is `board/`.

THE TARGET: {about}

START HERE: {start}. Leave this way in only when it is used up.

A FINDING is only what you made happen by running something. Look at the titles on `board/` first: the same cause is not a new finding.
Write each to `board/{name}-<n>.md`, at most 25 lines:
# <what is wrong, one line>
severity: high | middle | low
steps: <commands or inputs from a clean copy, so that another can repeat them word for word>
expected: <what, and where that is promised>
seen: <the output that shows it>

THEN CHECK. When your way in is used up, or after two thirds of your time: take a finding of ANOTHER hunter that has no `.check.md` yet, follow its steps in your own copy, nothing else, and write
`board/<its file name>.check.md`. First line: `REPEATED` or `NOT REPEATED`. Below: your name, what you ran, what you saw. One check per finding. Do as many as time allows.

TIME: {minutes:.0f} minutes. Repair nothing, install nothing, stop no program, write only in `{name}/` and `board/`. If you find nothing, say so: that is a result.
End with one line: how many findings, how many checks.
"""


def new(want: argparse.Namespace) -> None:
    root, target = pathlib.Path(want.folder).resolve(), pathlib.Path(want.target).resolve()
    if not target.is_dir() or root.is_relative_to(target):
        sys.exit("--target must be a folder, and the hunt must not lie inside it")
    asked = [re.fullmatch(r"(\w+):(.+):([1-9]\d?)", h) for h in want.hunters]
    if not all(asked) or not 1 <= want.minutes <= 600:
        sys.exit("--hunters takes tool:model:how many (1 to 99), --minutes 1 to 600")
    hunters = [(m[1], m[2]) for m in asked for _ in range(int(m[3]))]
    try:
        root.mkdir(parents=True)
    except FileExistsError:
        sys.exit(f"{root} is there already: a hunt gets a new folder")
    try:
        fill(want, root, target, hunters)
    except (OSError, shutil.Error) as error:
        shutil.rmtree(root, ignore_errors=True)
        sys.exit(f"The target could not be copied, so there is no hunt: {str(error)[:300]}")
    print(f"{len(hunters)} hunters ready. Start: python {pathlib.Path(__file__).with_name('headless.py')} {root / 'jobs.json'}")


def fill(want: argparse.Namespace, root: pathlib.Path, target: pathlib.Path, hunters: list[tuple[str, str]]) -> None:
    (root / "board").mkdir()
    jobs = []
    for i, (tool, model) in enumerate(hunters):
        name = f"h{i + 1}"
        shutil.copytree(target, root / name / "target", ignore=shutil.ignore_patterns(".git", "node_modules", ".venv", "__pycache__", ".cache", ".env"))
        (root / f"{name}.md").write_text(BRIEF.format(name=name, about=want.about, start=STARTS[(i + want.first) % len(STARTS)], minutes=want.minutes), encoding="utf-8")
        jobs.append({"name": name, "tool": tool, "model": model, "folder": str(root), "brief": f"{name}.md", "minutes": want.minutes + 3})
    (root / "jobs.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")


def read_board(root: pathlib.Path) -> dict[str, list[tuple[str, str, str]]]:
    """Findings by what the check said: file, severity, title."""
    piles: dict[str, list[tuple[str, str, str]]] = {"CONFIRMED": [], "DISPUTED": [], "UNCHECKED": []}
    for f in sorted((root / "board").glob("*.md")):
        if f.name.endswith(".check.md") or not f.is_file():
            continue
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        title = next((line.lstrip("# ").strip() for line in text.splitlines() if line.strip()), "(empty)")
        found = re.search(r"\n\W*severity\W+(high|middle|medium|low)", text, flags=re.I)      # not in the title
        check = next((c for c in (f.with_name(f.stem + ".check.md"), f.with_name(f.name + ".check.md")) if c.is_file()), None)
        said = re.search(r"\b(NOT\s+REPEATED|REPEATED)\b", check.read_text(encoding="utf-8-sig", errors="replace")) if check else None
        pile = "UNCHECKED" if not said else "DISPUTED" if said[1].startswith("NOT") else "CONFIRMED"
        piles[pile].append((f.name, found.group(1).lower() if found else "?", title))
    for rows in piles.values():
        rows.sort(key=lambda r: ("high", "middle", "medium", "low", "?").index(r[1]))
    return piles


def board(want: argparse.Namespace) -> None:
    if not (pathlib.Path(want.folder) / "board").is_dir():
        sys.exit(f"no board in {want.folder}")
    for pile, rows in read_board(pathlib.Path(want.folder)).items():
        print(f"{pile} {len(rows)}")
        for name, severity, title in rows:
            print(f"  {severity:6} {name:12} {title[:150]}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    kinds = ask.add_subparsers(required=True)
    one = kinds.add_parser("new")
    one.add_argument("folder")
    one.add_argument("--target", required=True)
    one.add_argument("--hunters", nargs="+", required=True, help="tool:model:how many")
    one.add_argument("--about", required=True)
    one.add_argument("--minutes", type=float, default=15)
    one.add_argument("--first", type=int, default=0, help="begin with this way in (0 to 9)")
    one.set_defaults(do=new)
    two = kinds.add_parser("board")
    two.add_argument("folder")
    two.set_defaults(do=board)
    want = ask.parse_args()
    want.do(want)


if __name__ == "__main__":
    main()
