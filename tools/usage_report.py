"""Where the tokens went on this PC: Claude Code, Codex and OpenCode, from their own logs. Numbers only, never content.

  python usage_report.py                  the last 30 days
  python usage_report.py --days 7 --project boom
  python usage_report.py --session ID     one session (the first letters of its id are enough)
  python usage_report.py --since "2026-12-29 07:00"      what one piece of work took: run it before and after

A price is the public list price in US dollars. On a subscription it is no bill: it weighs reading, writing and answering
against each other, so that two ways of working can be compared with one number. The numbers of logs that Claude Code has
deleted since the last run are kept.
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import contextlib
import datetime
import json
import os
import pathlib
import sqlite3
import statistics
import sys

HOME = pathlib.Path.home()
CACHE = pathlib.Path(__file__).resolve().parent.parent / ".cache" / "usage.sqlite3"
FORMAT = 4                                   # raise it when what is kept of a log changes

# Dollars for a million tokens: new input, 5-minute cache write, 1-hour cache write, cache read, output.
# https://platform.claude.com/docs/en/about-claude/pricing, read on 2026-12-29. The first name that fits counts.
PRICES = (
    ("claude-fable-5-2", 8, 10, 16, .20, 40), ("claude-fable-5-1", 10, 12.5, 20, .25, 50), ("claude-fable-5", 10, 12.5, 20, 1, 50),
    ("claude-opus-5-6", 4, 5, 8, .20, 20), ("claude-opus-5-5", 4, 5, 8, .20, 20), ("claude-opus-5", 5, 6.25, 10, .50, 25),
    *((f"claude-opus-4-{n}", 5, 6.25, 10, .50, 25) for n in "8765"), ("claude-opus-4", 15, 18.75, 30, 1.50, 75),
    ("claude-sonnet-5-6", 2, 2.5, 4, .10, 10), ("claude-sonnet-5-5", 2, 2.5, 4, .10, 10), ("claude-sonnet-5", 2, 2.5, 4, .20, 10),
    ("claude-sonnet-4", 3, 3.75, 6, .30, 15),
    ("claude-haiku-5-5", .10, .125, .20, .01, .50), ("claude-haiku-4-5", 1, 1.25, 2, .10, 5),
)
CALL = "app, session, project, side, ts, model, effort, fresh, write5, write60, read, output, cost"


def parts(row: dict) -> tuple[float, float, float, float]:
    """What a call cost: new input, cache writes, cache reads, output (zeros without a known price)."""
    model = row["model"] or ""
    price = next((p[1:] for p in PRICES if model.startswith(p[0])), None)
    if price is None:
        return (row["cost"] or 0, 0, 0, 0)
    size = row["fresh"] + row["write5"] + row["write60"] + row["read"]
    k = 5 if model.startswith("claude-haiku-5-5") and size > 100_000 else 1       # its long prompts cost five times as much
    return (k * row["fresh"] * price[0] / 1e6, k * (row["write5"] * price[1] + row["write60"] * price[2]) / 1e6,
            k * row["read"] * price[3] / 1e6, k * row["output"] * price[4] / 1e6)


def num(x: object) -> int:
    return int(x) if isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) < 1e15 else 0


def rows_of(path: pathlib.Path, *words: str):
    """The lines that hold one of the words, as (number, object). A line that is not one object is passed over."""
    with path.open(encoding="utf-8", errors="replace") as lines:
        for n, line in enumerate(lines):
            if any(w in line for w in words):
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    yield n, row


def part(x: object) -> dict:
    return x if isinstance(x, dict) else {}


def read_claude(path: str) -> tuple[list[tuple], list[tuple]]:
    """The calls of one log (the last line of a call counts), and how many characters each tool brought in on each day."""
    p = pathlib.Path(path)
    inside = p.relative_to(HOME / ".claude" / "projects").parts
    side = int(len(inside) > 2)
    session, project = (inside[1] if side else p.stem), inside[0]
    calls: dict[str, tuple] = {}
    names: dict[str, str] = {}
    fills: collections.Counter = collections.Counter()
    for n, row in rows_of(p, '"usage"', '"tool_result"'):
        message, when = part(row.get("message")), str(row.get("timestamp") or "")
        content = [c for c in message.get("content") if isinstance(c, dict)] if isinstance(message.get("content"), list) else []
        if row.get("type") == "assistant" and isinstance(message.get("usage"), dict):
            use = message["usage"]
            made = part(use.get("cache_creation"))
            write5, write60 = num(made.get("ephemeral_5m_input_tokens")), num(made.get("ephemeral_1h_input_tokens"))
            if not write5 and not write60:
                write5 = num(use.get("cache_creation_input_tokens"))
            calls[str(message.get("id") or row.get("uuid") or f"{p}:{n}")] = (
                "claude", session, project, side, when, str(message.get("model") or ""), str(row.get("effort") or ""), num(use.get("input_tokens")),
                write5, write60, num(use.get("cache_read_input_tokens")), num(use.get("output_tokens")), None)
            names.update((str(c.get("id")), str(c.get("name"))) for c in content if c.get("type") == "tool_use")
        elif row.get("type") == "user":
            for c in content:
                if c.get("type") == "tool_result":
                    body = c.get("content")
                    texts = [body] if isinstance(body, str) else [x.get("text") for x in body if isinstance(x, dict)] if isinstance(body, list) else []
                    fills[names.get(str(c.get("tool_use_id"))) or "?", when[:10]] += sum(len(t) for t in texts if isinstance(t, str))
    return [(key, *call) for key, call in calls.items()], [("claude", session, side, tool, day, n) for (tool, day), n in fills.items()]


def read_codex(path: str) -> tuple[list[tuple], list[tuple]]:
    p, model, effort, project, calls = pathlib.Path(path), "", "", "", []
    for n, row in rows_of(p, '"turn_context"', '"token_count"'):
        body = part(row.get("payload"))
        if row.get("type") == "turn_context":
            model, effort, project = str(body.get("model") or ""), str(body.get("effort") or ""), pathlib.PurePath(str(body.get("cwd") or "")).name
        use = part(part(body.get("info")).get("last_token_usage")) if body.get("type") == "token_count" else {}
        if use:
            read = num(use.get("cached_input_tokens"))
            calls.append((f"{p.stem}:{n}", "codex", p.stem[-36:], project, 0, str(row.get("timestamp") or ""), model, effort,
                          max(0, num(use.get("input_tokens")) - read), 0, 0, read, num(use.get("output_tokens")), None))
    return calls, []


def read_opencode(path: str) -> tuple[list[tuple], list[tuple]]:
    calls = []
    with contextlib.closing(sqlite3.connect(f"file:{pathlib.Path(path).as_posix()}?mode=ro", uri=True)) as db:
        for key, session, made, data in db.execute("select id, session_id, time_created, data from session_message where data like '%\"tokens\"%'"):
            try:
                row = part(json.loads(data))
            except ValueError:
                continue
            use, model = part(row.get("tokens")), part(row.get("model"))
            if use:
                cache = part(use.get("cache"))
                price = row.get("cost")
                calls.append((key, "opencode", session, "", 0, stamp(max(0, num(made)) / 1000), f"{model.get('providerID')}/{model.get('id')}", str(model.get("variant") or ""),
                              num(use.get("input")), num(cache.get("write")), 0, num(cache.get("read")), num(use.get("output")) + num(use.get("reasoning")),
                              price if isinstance(price, (int, float)) and not isinstance(price, bool) else None))
    return calls, []


def stamp(seconds: float) -> str:
    return datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def refresh() -> sqlite3.Connection:
    """The kept numbers, brought up to date. A damaged cache is thrown away and read anew."""
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    for last in (False, True):
        db = sqlite3.connect(CACHE)
        db.row_factory = sqlite3.Row
        try:
            read_logs(db)
            return db
        except sqlite3.DatabaseError as error:
            db.close()
            if last or isinstance(error, sqlite3.OperationalError):    # in use or no room: the file itself is sound
                raise
            CACHE.unlink()
    raise AssertionError("not reached")


def read_logs(db: sqlite3.Connection) -> None:
    """Only logs that changed are read again."""
    if db.execute("pragma user_version").fetchone()[0] != FORMAT:
        db.executescript(f"""drop table if exists files; drop table if exists calls; drop table if exists fills;
            create table files (path text primary key, size int, changed real);
            create table calls (id text primary key, path text, {CALL}); create index by_path on calls (path);
            create table fills (path text, app, session, side, tool, day, chars int); create index fills_path on fills (path);
            pragma user_version = {FORMAT};""")
    logs = [(read_claude, f) for f in (HOME / ".claude/projects").glob("**/*.jsonl")]
    logs += [(read_codex, f) for d in ("sessions", "archived_sessions") for f in (HOME / ".codex" / d).glob("**/*.jsonl")]
    logs += [(read_opencode, f) for f in (HOME / ".local/share/opencode").glob("opencode.db")]
    known = {row["path"]: (row["size"], row["changed"]) for row in db.execute("select * from files")}
    todo = []
    for reader, f in logs:
        state = f.stat()
        if known.get(str(f)) != (state.st_size, state.st_mtime) or reader is read_opencode:
            todo.append((reader, str(f), state.st_size, state.st_mtime))
    todo.sort(key=lambda t: -t[2])
    with concurrent.futures.ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) // 2))) as pool:
        work = {pool.submit(reader, path): (path, size, changed) for reader, path, size, changed in todo}
        for done in concurrent.futures.as_completed(work):
            path, size, changed = work[done]
            try:
                calls, fills = done.result()
            except (OSError, sqlite3.Error) as error:
                print(f"not read: {path} ({type(error).__name__})", file=sys.stderr)
                continue
            with db:
                db.execute("delete from fills where path = ?", (path,))
                db.execute("delete from calls where path = ?", (path,))
                # A resumed or forked session repeats the calls of the first one: a call counts once.
                db.executemany(f"insert or ignore into calls (id, path, {CALL}) values (?, ?{', ?' * 13})", ((c[0], path, *c[1:]) for c in calls))
                db.executemany("insert into fills values (?, ?, ?, ?, ?, ?, ?)", ((path, *f) for f in fills))
                db.execute("insert or replace into files values (?, ?, ?)", (path, size, changed))


def table(title: str, head: tuple, rows: list[tuple]) -> None:
    print(f"\n{title}")
    rows = [tuple(f"{v:,.0f}" if isinstance(v, (int, float)) else str(v) for v in row) for row in rows]
    wide = [max(len(r[i]) for r in [head, *rows]) for i in range(len(head))]
    for row in [head, *rows]:
        print("  " + "  ".join(v.ljust(w) if i == 0 else v.rjust(w) for i, (v, w) in enumerate(zip(row, wide))))


def money(x: float) -> str:
    return f"${x:,.2f}" if x < 100 else f"${x:,.0f}"


def share(x: float, of: float) -> str:
    return f"{100 * x / of:.0f}%" if of else "-"


def report(calls: list[dict], fills: collections.Counter) -> None:
    for c in calls:
        c["parts"] = parts(c)
        c["total"] = sum(c["parts"])
        c["size"] = c["fresh"] + c["write5"] + c["write60"] + c["read"]
    whole = sum(c["total"] for c in calls)
    groups: dict[tuple, list[dict]] = collections.defaultdict(list)
    for c in calls:
        groups[c["app"], c["model"] or "?"].append(c)
    table("BY MODEL (price: public list price)", ("app model", "calls", "M read", "M new", "M out", "price", "share"), [
        (f"{app} {model}", len(g), f"{sum(c['read'] for c in g) / 1e6:.1f}", f"{sum(c['size'] - c['read'] for c in g) / 1e6:.1f}",
         f"{sum(c['output'] for c in g) / 1e6:.2f}", money(sum(c["total"] for c in g)) if any(c["total"] for c in g) else "-",
         share(sum(c["total"] for c in g), whole))
        for (app, model), g in sorted(groups.items(), key=lambda kv: -sum(c["total"] for c in kv[1])) if model != "<synthetic>"])

    claude = [c for c in calls if c["app"] == "claude" and c["total"]]
    if not claude:
        return
    total = sum(c["total"] for c in claude)
    names = ("new input", "writing new context to the cache", "reading the context again", "answers and thinking")
    table("CLAUDE CODE: WHAT IS PAID FOR", ("what", "price", "share"),
          [(n, money(sum(c["parts"][i] for c in claude)), share(sum(c["parts"][i] for c in claude), total)) for i, n in enumerate(names)])
    bands = ((0, 100), (100, 200), (200, 300), (300, 500), (500, 10_000))
    rows = []
    for low, high in bands:
        g = [c for c in claude if low * 1000 <= c["size"] < high * 1000]
        if g:
            rows.append((f"{low} to {high} k" if high < 10_000 else f"over {low} k", len(g), share(sum(c["total"] for c in g), total),
                         f"{100 * sum(c['total'] for c in g) / len(g):.1f} ct"))
    table("BY SIZE OF THE CONTEXT AT THE CALL", ("context", "calls", "share of price", "price of one call"), rows)
    for title, key in (("BY WHO WORKED", lambda c: "helpers (subagents, workflows)" if c["side"] else "main sessions"),
                       ("BY EFFORT", lambda c: f"{c['model']} {c['effort'] or '-'}"), ("BY PROJECT", lambda c: c["project"][-46:])):
        kinds: dict[str, list[dict]] = collections.defaultdict(list)
        for c in claude:
            kinds[key(c)].append(c)
        top = sorted(kinds.items(), key=lambda kv: -sum(c["total"] for c in kv[1]))[:8]
        table(title, ("", "calls", "price", "share", "price of one call", "tokens out a call"), [
            (name, len(g), money(sum(c["total"] for c in g)), share(sum(c["total"] for c in g), total),
             f"{100 * sum(c['total'] for c in g) / len(g):.1f} ct", sum(c["output"] for c in g) / len(g)) for name, g in top])
    if fills:
        every = sum(fills.values())
        table("WHAT TOOLS BROUGHT INTO THE CONTEXT (by characters)", ("tool", "M characters", "share"),
              [(tool, f"{n / 1e6:.1f}", share(n, every)) for tool, n in fills.most_common(10)])

    sessions: dict[str, list[dict]] = collections.defaultdict(list)
    for c in claude:
        if not c["side"] and c["ts"]:
            sessions[c["session"]].append(c)
    if not sessions:
        return                                                     # helpers only: what follows is about main sessions
    for g in sessions.values():
        g.sort(key=lambda c: c["ts"])
    cold = cold_price = 0
    waits = []
    for g in sessions.values():
        for before, c in zip(g, g[1:]):
            if c["size"] > 50_000 and c["read"] < c["size"] / 2 and c["size"] > before["size"] * .8:
                cold += 1
                cold_price += c["parts"][1] + c["parts"][0]
                waits.append(minutes(before["ts"], c["ts"]))
    print(f"\nTHE WHOLE CONTEXT WRITTEN AGAIN (the cache had run out or was lost): {cold} times, {money(cold_price)}, {share(cold_price, total)}"
          + (f"; after a pause of {statistics.median(waits):.0f} minutes (the middle one)" if waits else ""))
    first = statistics.median(g[0]["size"] for g in sessions.values())
    print(f"A SESSION BEGINS with {first / 1000:.0f} k tokens before any work (the middle one of {len(sessions)}): rules, tools, skills, memory")
    print("IF EVERY MAIN SESSION HAD STARTED AFRESH at a given size (it reads its state and files again, 30 k each time):")
    main = sum(c["total"] for g in sessions.values() for c in g)
    for limit in (150_000, 200_000, 300_000, 400_000, 500_000):
        saved, breaks = 0.0, 0
        for g in sessions.values():
            size, last = g[0]["size"], g[0]["size"]
            for c in g[1:]:
                size = min(size + c["size"] - last, c["size"]) if c["size"] >= last else min(size, c["size"])
                last = c["size"]
                rate = c["parts"][2] / c["read"] if c["read"] else 0
                if size > limit:
                    size, breaks = first + 30_000, breaks + 1
                    saved -= size * rate * 40                      # written for an hour: forty times a read on today's models
                saved += (c["size"] - size) * rate
        print(f"  at {limit // 1000} k: {money(abs(saved))} {'less' if saved >= 0 else 'MORE'}, {share(abs(saved), main)} of what the main sessions took, {breaks} fresh starts")
    top = sorted(sessions.items(), key=lambda kv: -sum(c["total"] for c in kv[1]))[:8]
    table("THE MAIN SESSIONS THAT TOOK MOST", ("session", "calls", "price", "largest context", "days"), [
        (f"{key[:8]} {g[0]['project'][-30:]}", len(g), money(sum(c["total"] for c in g)), f"{max(c['size'] for c in g) / 1000:.0f} k",
         len({c["ts"][:10] for c in g})) for key, g in top])


def minutes(before: str, after: str) -> float:
    a, b = (datetime.datetime.fromisoformat(t.replace("Z", "+00:00")) for t in (before, after))
    return (b - a).total_seconds() / 60


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--days", type=float, default=30)
    ask.add_argument("--since", help='a time on this PC, "2026-12-29 07:00"; takes the place of --days')
    ask.add_argument("--project", default="", help="part of the project folder's name")
    ask.add_argument("--session", default="", help="the first letters of a session's id")
    want = ask.parse_args()
    db = refresh()
    now = datetime.datetime.now().astimezone()
    try:
        begin = datetime.datetime.fromisoformat(want.since).astimezone() if want.since is not None else now - datetime.timedelta(days=36_500 if want.session else want.days)
    except (ValueError, OverflowError):
        ask.error('--since takes "2026-12-29 07:00", --days a number of days')
    since = begin.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    where = "ts >= ? and instr(lower(project), lower(?)) and substr(session, 1, length(?)) = ?" if want.project else "ts >= ? and substr(session, 1, length(?)) = ?"
    values = (since, *([want.project] if want.project else []), want.session, want.session)
    calls = [dict(row) for row in db.execute(f"select {CALL} from calls where {where}", values)]
    if not calls:
        sys.exit("No calls in that time.")
    fills: collections.Counter = collections.Counter()
    for tool, n in db.execute(f"""select tool, sum(chars) from fills where app = 'claude' and session in
                                  (select distinct session from calls where {where}) and day >= ? group by tool""", (*values, since[:10])):
        fills[tool] = n
    first = min(c["ts"] for c in calls)
    print(f"{len(calls):,} calls from {first[:10]} to {max(c['ts'] for c in calls)[:10]} (UTC), numbers only")
    report(calls, fills)


if __name__ == "__main__":
    main()
