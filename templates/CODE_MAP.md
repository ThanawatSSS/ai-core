# Code Map Format (`docs/map/`)

The map tells an agent how the project works, how its parts connect, and what to read before changing a part. It is a guide to the code, not a copy of it.

## The tree
- The map is one tree. `root` is the project. Level 1 is what runs or ships on its own (a process, an app, an installer, the build tools). Below it come areas, then parts, down to the file or small group of files that does one job.
- **Node ID:** the path from the root in lowercase words joined by dots: `root.runtime.approvals.store`. Reading the ID alone tells you the line it hangs on.
- **One parent:** the part that owns the code. A part many others use still has one owner; the others are cross-links.
- **Cross-link:** `root.a.b -> root.c.d (how: import | process | pipe | http | message | file | database)`, written on both nodes.
- **New code:** put it under the node that owns its job. It goes straight under `root` only when it starts on its own. If no parent fits, ask before inventing a branch.
- **Every source file belongs to exactly one node**, so any file traces up to `root` and any node traces down to its files.

## How to build it
1. Agree the list of areas with the user or the main orchestrator. An area is a part with one responsibility, not simply a folder.
2. For each area, read all its source files in full, then who calls it and what it calls. Follow connections that no import shows: processes, pipes, HTTP, message types, shared files, database tables, names used as text in another language.
3. Write one page per area, then the router last.
4. Check it: every path and symbol named exists, every source file belongs to exactly one node, every node has a parent that exists up to `root`, and every cross-link is named on both sides. Make this an automated test where the project has tests.
5. A reviewer who did not write the map checks the connections and traps against the code before it is accepted.

Keep each page to about 150 lines. Leave out what one command shows (line counts, full import lists, every function) and history. Cite `path` and symbol name, not line numbers. Write "not established" for anything you could not confirm; never guess.

## Router: `docs/map/README.md`
- **How it runs:** the processes or stages from start to finish, and how they talk to each other (one small diagram).
- **Tree:** every node down to level 3, one line each: ID, what it does in a few words, page.
- **Main flows:** the 5 to 10 most important paths, each as node ID -> node ID with the entry file.
- **Find your area:** a table: "If you change..." | page | paths it owns.
- **Cross-area contracts:** names, schemas, files and versions that several areas must change together.

## Area page: `docs/map/<area>.md`
- **Trace:** this page's node ID, and its parent.
- **Nodes:** the tree below this node: ID, the job, its files.
- **Does:** what it is responsible for, and what it is not (2 to 4 lines).
- **Owns:** its paths and the data it stores.
- **Entry points:** where work comes in (file and symbol).
- **How it works:** the main steps in order.
- **Cross-links:** called by / calls, each by node ID with how (import, process, pipe, HTTP, file) and the file on each side.
- **Read before you change this:** the files to read in full, each with the reason.
- **If you change X, also check Y:** the links that are easy to miss.
- **Rules and traps:** what must stay true, and mistakes the code or its tests show are easy to make.
- **Tests:** what to run for this area.
