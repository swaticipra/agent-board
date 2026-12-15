"""Run with: uv run test_board.py  (uses a temporary board, not your real one)"""
import os
import tempfile

os.environ["AGENT_BOARD_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")

from server import add_task, claim_task, list_tasks, release_task  # noqa: E402

assert add_task("login") == "Added."
assert add_task("login") == "Added."            # adding twice is harmless
assert list_tasks() == ["login: free"]

assert claim_task("login", "AI 1") == "yours"
assert claim_task("login", "AI 2") == "taken"
assert claim_task("nope", "AI 1") == "no such task"
assert list_tasks() == ["login: AI 1"]

assert release_task("login", "AI 2") == "Not your task to release"
assert release_task("login", "AI 1") == "released"
assert list_tasks() == ["login: free"]

assert claim_task("login", "AI 2") == "yours"   # free again, so AI 2 can take it

print("All tests passed.")
 