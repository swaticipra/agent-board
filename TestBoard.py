"""Run with: uv run test_board.py  (uses a temporary board, not your real one)"""
import os
import sqlite3
import tempfile

os.environ["AGENT_BOARD_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from server import add_task, claim_task, complete_task, connect, list_tasks, release_task  # noqa: E402

assert add_task("login") == "Added."
assert add_task("login") == "Added."            # adding twice is harmless
assert list_tasks() == ["login: free"]

assert claim_task("login", "AI 1") == "yours"
assert claim_task("login", "AI 2") == "taken"
assert claim_task("nope", "AI 1") == "no such task"
assert list_tasks() == ["login: claimed by AI 1"]

# giving up: only the owner can release, and then it is free again
assert release_task("login", "AI 2") == "Not your task to release"
assert release_task("login", "AI 1") == "released"
assert list_tasks() == ["login: free"]
assert claim_task("login", "AI 2") == "yours"

# finishing: only the owner can complete, and a done task can't be redone
assert complete_task("login", "AI 1") == "Not your task, or already done"
assert complete_task("login", "AI 2") == "completed"
assert list_tasks() == ["login: done by AI 2"]
assert claim_task("login", "AI 1") == "already done"
assert release_task("login", "AI 2") == "Not your task to release"   # can't undo a finished task
assert complete_task("login", "AI 2") == "Not your task, or already done"

# connect() must close the connection when the `with` block ends
with connect() as db:
    pass
try:
    db.execute("SELECT 1")
    raise AssertionError("connection was left open")
except sqlite3.ProgrammingError:
    pass  # good: using a closed connection is an error

# The README's copy-paste instructions must match examples/instructions.md
from pathlib import Path  # noqa: E402

here = Path(__file__).parent
readme = (here / "README.md").read_text()
block = readme.split("```markdown\n")[1].split("```")[0]
assert block == (here / "examples" / "instructions.md").read_text(), "README and instructions.md differ"

print("All tests passed.")
