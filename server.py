"""Agent Board: a tiny MCP server where AI agents claim tasks.

Before starting work, an agent MUST list the board and claim one task.
Other agents see the task is taken and will pick a different one.

"""
import os
import sqlite3
from pathlib import Path

from mcp.server import MCPServer

mcp = MCPServer("agent-board")

# The board is saved in this file. Set AGENT_BOARD_DB to use another location.
DB = Path(os.environ.get("AGENT_BOARD_DB", Path(__file__).parent / "board.db"))


def connect():
    """Open the notebook, creating the table the first time."""
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS tasks (task TEXT PRIMARY KEY, owner TEXT)")
    return db


@mcp.tool()
def add_task(name: str) -> str:
    """Add a new task to the board. Adding the same task twice does nothing."""
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO tasks VALUES (?, NULL)", (name,))
    return "Added."


@mcp.tool()
def claim_task(task: str, agent: str) -> str:
    """Claim a task, only if nobody has it. Call this before starting the work."""
    with connect() as db:
        result = db.execute(
            "UPDATE tasks SET owner = ? WHERE task = ? AND owner IS NULL",
            (agent, task),
        )
        if result.rowcount == 1:
            return "yours"
        exists = db.execute("SELECT 1 FROM tasks WHERE task = ?", (task,)).fetchone()
    return "taken" if exists else "no such task"


@mcp.tool()
def release_task(task: str, agent: str) -> str:
    """Give a task back, only if you own it. Call this when you finish or give up."""
    with connect() as db:
        result = db.execute(
            "UPDATE tasks SET owner = NULL WHERE task = ? AND owner = ?",
            (task, agent),
        )
    return "released" if result.rowcount == 1 else "Not your task to release"


@mcp.tool()
def list_tasks() -> list[str]:
    """Show every task and who has it. Call this before choosing what to work on."""
    with connect() as db:
        rows = db.execute("SELECT task, owner FROM tasks").fetchall()
    return [f"{task}: {owner or 'free'}" for task, owner in rows]


if __name__ == "__main__":
    mcp.run()
