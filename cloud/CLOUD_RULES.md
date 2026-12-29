
# Cloud Rules (this machine only)

You run in a cloud session: a fresh Linux machine with a clone of the repository, not the user's PC.

- **Commit and push without being asked:** on a branch of your own, after every finished step and before you end a turn. It is the user's standing order for this machine, since what is not pushed can be lost with it. The default branch (`main`, `master`) goes live: if you stand on it, make your own branch first, and push to it only on the user's word.
- **Not on this machine:** the user's files outside the repository, Windows and its programs (Boom, SketchUp), a graphics card, the other AI tools (Antigravity, OpenCode). Free Linux programs a job needs (ffmpeg, Blender on the processor) you may install. Do every part that runs here, report a check as run on Linux, and end with what is left to do on the PC.
- **State:** a project worked on in the cloud keeps `.context/PROJECT_STATE.md` and `TRIED.md` in git. Read both before you start. If git calls them ignored, put the four lines of `state-handoff`, section 3, into `.gitignore`. Where they are missing, the user has not chosen this for the project: go by the sheet and `git log`, start none here, and say so when the order leans on earlier work.
- **Main chat, or one of several:** you are the project's main chat unless your order says that several chats work on it at once. The main chat writes the state with its work, and may use sub-agents on this machine (Rule 4). One of several commits and pushes its work just the same, and only reads the two state files, also when its order asks it to note something: that goes into its report (what changed, checks, what was tried, next step) in the pull request or the last message.
- **Sub-agents** are Claude models here. Name the model for each: `haiku` for simple checks, `sonnet` for search and routine work, `opus` for features, fixes and review.
- **The user is out, often on a phone:** go on with everything an open question does not touch, and put the question at the end, short.
- **Not in your lists?** A core skill: read `~/.ai-core/skills/<name>/SKILL.md`. The adviser: a fresh read-only sub-agent told to follow `~/.ai-core/agents/advisor.md`.
