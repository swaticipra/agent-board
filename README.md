## Agent Board

A tiny [MCP] server where AI coding agents claim tasks, so two agents don't do the same work.

Think of a chore chart on a fridge: before washing the dishes you write your name next to "dishes", and everyone else sees it's taken.

```
Agent #1 ── claim "login page"    ──▶       📋 board      ◀──   claim "login page" ── Agent #2
                                            │                   
                             Agent #1: "yours"                  Agent #2: "taken" → picks another task
```

It works with any MCP client that can run a local (stdio) server: Claude Code, Claude Desktop, Cursor, VS Code (Copilot agent mode), Codex CLI, Windsurf, Gemini CLI and others. The server uses only standard MCP, nothing specific to one app.

Status: early version (v0.1). Feedback welcome!

## How it Works

![Agent Board: how two agents share tasks](./howItWorks/demo.gif)



## Tools

`add_task(name)` --> Put a new task on the board

`list_tasks()` --> See every task and who has it (or `free`)

`claim_task(task, agent)` --> Take a task if nobody has it → `yours`, or if someone has it -> `taken` or `no such task` 

`release_task(task, agent)` -->  Give a task back (only the owner can do this)



You need uv and any MCP-compatible app.

bash

`git clone https://github.com/swaticipra/agent-board.git`

`cd agent-board`

`uv sync`

`uv run test_board.py`                                                    # should print: All tests passed.



## How it works

Each app launches its own copy of server.py on your computer and talks to it over standard input/output (the MCP "stdio" transport). Tasks live in a small SQLite file (board.db) next to server.py, so all copies on your machine share one board. Each claim is a single database update that only succeeds if the task has no owner, so two agents can't grab the same task at the same moment.

## Limits

The board lives on one machine. Agents on the same computer share it; agents on different computers don't (a hosted version would be the next step).
Agent names are just text, so the board trusts agents to use their own name.
No task descriptions, priorities or deadlines yet.


## Compatibility

The server speaks standard MCP over stdio. 
