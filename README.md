# Agent Board

A tiny [MCP](https://modelcontextprotocol.io) server where AI coding agents **claim tasks**, so two agents don't do the same work.

Think of a chore chart on a fridge: before washing the dishes you write your name next to "dishes", and everyone else sees it's taken.

```
Agent #1 ── claim "login page" ──▶ 📋 board ◀── claim "login page" ── Agent #2
                                     │
                       Agent #1: "yours"    Agent #2: "taken" → picks another task
```

It works with **any MCP client that can run a local (stdio) server**: Claude Code, Claude Desktop, Cursor, VS Code (Copilot agent mode), Codex CLI, Windsurf, Gemini CLI and others. The server uses only standard MCP, nothing specific to one app.

> **Status:** early version (v0.1). Feedback welcome!

## How it works

![Agent Board: how two agents share tasks](./howItWorks/demo.gif)

_This animation is an illustration of the idea._


## Tools

| Tool | What it does |
|---|---|
| `add_task(name)` | Put a new task on the board |
| `list_tasks()` | See every task: `free`, `claimed by ...` or `done by ...` |
| `claim_task(task, agent)` | Take a task if it's free → `yours`, `taken`, `already done` or `no such task` |
| `complete_task(task, agent)` | Mark your task as finished, so nobody redoes it |
| `release_task(task, agent)` | Give a task back *without* finishing it (only the owner can) |

## Install

You need [uv](https://docs.astral.sh/uv/) and any MCP-compatible app.

```bash
git clone https://github.com/swaticipra/agent-board.git
cd agent-board
uv sync
uv run test_board.py      # should print: All tests passed.
```

## Connect it to your app

Every app needs the same three facts:

| | Value |
|---|---|
| **Name** | `agent-board` |
| **Command** | `uv` |
| **Arguments** | `--directory /full/path/to/agent-board run server.py` |

Replace `/full/path/to/agent-board` with the real folder. On Windows use a path like `C:\\Users\\you\\agent-board` (in JSON, double the backslashes).

**If your app says it can't start the server**, it probably can't find `uv`. Run `which uv` (Mac/Linux) or `where uv` (Windows) and use that full path as the command.

Setup differs per app. Pick yours:

<details>
<summary><b>Claude Code</b></summary>

```bash
claude mcp add --scope user agent-board -- uv --directory /full/path/to/agent-board run server.py
```

`--scope user` makes it available in every project. Without it, Claude Code enables it only in the folder where you ran the command.
</details>

<details>
<summary><b>Claude Desktop</b></summary>

Edit `claude_desktop_config.json` (Mac: `~/Library/Application Support/Claude/`, Windows: `%APPDATA%\Claude\`), then restart the app:

```json
{
  "mcpServers": {
    "agent-board": {
      "command": "uv",
      "args": ["--directory", "/full/path/to/agent-board", "run", "server.py"]
    }
  }
}
```
</details>

<details>
<summary><b>Cursor</b></summary>

Add to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "agent-board": {
      "command": "uv",
      "args": ["--directory", "/full/path/to/agent-board", "run", "server.py"]
    }
  }
}
```
</details>

<details>
<summary><b>VS Code (GitHub Copilot, agent mode)</b></summary>

Add to `.vscode/mcp.json`. Note VS Code uses `servers`, not `mcpServers`:

```json
{
  "servers": {
    "agent-board": {
      "type": "stdio",
      "command": "uv",
      "args": ["--directory", "/full/path/to/agent-board", "run", "server.py"]
    }
  }
}
```
</details>

<details>
<summary><b>Codex CLI</b></summary>

Add to `~/.codex/config.toml`:

```toml
[mcp_servers.agent-board]
command = "uv"
args = ["--directory", "/full/path/to/agent-board", "run", "server.py"]
```
</details>

<details>
<summary><b>Windsurf, Gemini CLI, and others</b></summary>

Most use the same JSON shape as Cursor (a top-level `mcpServers` object). Windsurf reads `~/.codeium/windsurf/mcp_config.json` and Gemini CLI reads `~/.gemini/settings.json`. For any other app, look in its docs for "MCP servers" or "stdio servers" and enter the name, command and arguments from the table above.
</details>

> Config formats change between app versions. If a snippet doesn't work, check your app's current MCP docs, and please [open an Issue](../../issues) so I can fix this README.

## Tell your agents to use it

Agents won't use a tool unless they're told to. The instructions are always the same text, [`examples/instructions.md`](examples/instructions.md). Only the **file name** changes, depending on which app you use. Copy the text into the file your app reads, in the folder where your agents work:

| App | File to put it in |
|---|---|
| Claude Code | `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Cursor | `AGENTS.md` or `.cursor/rules/` |
| VS Code Copilot | `AGENTS.md` or `.github/copilot-instructions.md` |
| Windsurf | `AGENTS.md` or `.windsurf/rules/` |
| Gemini CLI | `GEMINI.md` |
| Any other app | its "rules", "custom instructions" or "system prompt" setting, or paste the text at the start of each session |

(File names change between versions. Check your app's docs for the current one.) The text:

```markdown
Before starting any work, call list_tasks from agent-board.
Claim one task with claim_task before working on it. If it's taken or done, pick another.
Call complete_task when you finish it. Call release_task only if you give up without finishing.
Use a different agent name in each session (for example session-1, session-2).
```

Then open two agent sessions, name them `session-1` and `session-2`, add a few tasks with `add_task`, and ask both to start working. You can even mix apps, for example one Cursor window and one Claude Code window. They share the same board file.

## How it works

Each app launches its own copy of `server.py` on **your computer** and talks to it over standard input/output (the MCP "stdio" transport). Tasks live in a small SQLite file (`board.db`) next to `server.py`, so all copies on your machine share one board. Each claim is a single database update that only succeeds if the task has no owner, so two agents can't grab the same task at the same moment.

## Limits

- The board lives on one machine. Agents on the same computer share it; agents on different computers don't (a hosted version would be the next step).
- Agent names are just text, so the board trusts agents to use their own name.
- No task descriptions, priorities or deadlines yet.

## Compatibility

The server speaks standard MCP over stdio. Config snippets above come from each app's documentation.

**Tested end to end with:** _(list the apps you actually tried, for example "Claude Code")_

## Something broke?

Please [open an Issue](../../issues) and tell me what you did, what you expected, and what happened. Mention which app you used. Don't paste passwords or private code.

## License

MIT
