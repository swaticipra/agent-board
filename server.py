"""Agent Board: a tiny MCP server where AI agents claim tasks.

Before starting work, an agent MUST list the board and claim one task.
Other agents see the task is taken and will pick a different one.

"""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from mcp.server import MCPServer

mcp = MCPServer("agent-board")

# The board is saved in this file. Set AGENT_BOARD_DB to use another location.
DB = Path(os.environ.get("AGENT_BOARD_DB", Path(__file__).parent / "board.db"))


@contextmanager
def connect():
    """Open the notebook, then save and close it when the `with` block ends."""
    db = sqlite3.connect(DB)
    try:
        db.execute("CREATE TABLE IF NOT EXISTS tasks (task TEXT PRIMARY KEY, owner TEXT, done int)")
        with db:  # saves the changes, or undoes them if something failed
            yield db
    finally:
        db.close()  # always close, even after an error


@mcp.tool()
def add_task(name: str) -> str:
    """Add a new task to the board. Adding the same task twice does nothing."""
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO tasks VALUES (?, NULL, 0)", (name,))
    return "Added."


@mcp.tool()
def claim_task(task: str, agent: str) -> str:
    """Claim a task, only if it is free. Call this before starting the work."""
    with connect() as db:
        result = db.execute(
            "UPDATE tasks SET owner = ? WHERE task = ? AND owner IS NULL AND done = 0",
            (agent, task),
        )
        if result.rowcount == 1:
            return "yours"
        row = db.execute("SELECT done FROM tasks WHERE task = ?", (task,)).fetchone()
    if row is None:
        return "no such task"
    return "already done" if row[0] == 1 else "taken"


@mcp.tool()
def complete_task(task: str, agent: str) -> str:
    """Mark a task as done, only if you own it. Call this when you finish the work."""
    with connect() as db:
        result = db.execute(
            "UPDATE tasks SET done = 1 WHERE task = ? AND owner = ? AND done = 0",
            (task, agent),
        )
    return "completed" if result.rowcount == 1 else "Not your task, or already done"


@mcp.tool()
def release_task(task: str, agent: str) -> str:
    """Give a task back WITHOUT finishing it. Only the owner can, and only if not done."""
    with connect() as db:
        result = db.execute(
            "UPDATE tasks SET owner = NULL WHERE task = ? AND owner = ? AND done = 0",
            (task, agent),
        )
    return "released" if result.rowcount == 1 else "Not your task to release"


@mcp.tool()
def list_tasks() -> list[str]:
    """Show every task and its status. Call this before choosing what to work on."""
    with connect() as db:
        rows = db.execute("SELECT task, owner, done FROM tasks").fetchall()
    lines = []
    for task, owner, done in rows:
        if done:
            status = f"done by {owner}"
        elif owner:
            status = f"claimed by {owner}"
        else:
            status = "free"
        lines.append(f"{task}: {status}")
    return lines


if __name__ == "__main__":
    mcp.run()
