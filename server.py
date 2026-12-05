from pathlib import Path
import sqlite3
from mcp.server.mcpserver import MCPServer

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tasks.db"

mcp = MCPServer("TaskTracker")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'general',
                status TEXT NOT NULL DEFAULT 'open'
            )
            """
        )
        conn.commit()


init_db()


@mcp.tool()
def add_task(title: str, category: str = "general") -> str:
    """Add a new task to the SQLite task tracker and return the created task ID."""
    clean_title = title.strip()
    clean_category = category.strip().lower() or "general"

    if not clean_title:
        return "Error: task title cannot be empty."

    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO tasks (title, category, status) VALUES (?, ?, 'open')",
            (clean_title, clean_category),
        )
        conn.commit()
        task_id = cursor.lastrowid

    return f"Added task #{task_id}: '{clean_title}' [category={clean_category}, status=open]"


@mcp.tool()
def list_tasks(status: str = "all") -> str:
    """List tasks from SQLite filtered by status ('all', 'open', or 'done')."""
    normalized = status.strip().lower()
    if normalized not in {"all", "open", "done"}:
        return "Error: status must be 'all', 'open', or 'done'."

    with get_connection() as conn:
        if normalized == "all":
            rows = conn.execute("SELECT id, title, category, status FROM tasks ORDER BY id").fetchall()
        else:
            rows = conn.execute(
                "SELECT id, title, category, status FROM tasks WHERE status = ? ORDER BY id",
                (normalized,),
            ).fetchall()

    if not rows:
        return f"No tasks found for status='{normalized}'."

    lines = [f"#{r['id']} [{r['status']}] ({r['category']}) {r['title']}" for r in rows]
    return "\n".join(lines)


@mcp.tool()
def complete_task(task_id: int) -> str:
    """Mark an existing task as 'done' by its task ID."""
    with get_connection() as conn:
        cursor = conn.execute(
            "UPDATE tasks SET status = 'done' WHERE id = ?",
            (task_id,),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return f"Error: no task found with ID #{task_id}."

    return f"Marked task #{task_id} as done."


@mcp.resource("tasks://summary")
def get_tasks_summary() -> str:
    """Return a quick summary count of open and completed tasks."""
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) AS cnt FROM tasks").fetchone()["cnt"]
        open_cnt = conn.execute("SELECT COUNT(*) AS cnt FROM tasks WHERE status = 'open'").fetchone()["cnt"]
        done_cnt = conn.execute("SELECT COUNT(*) AS cnt FROM tasks WHERE status = 'done'").fetchone()["cnt"]

    return f"Tasks Summary -> Total: {total} | Open: {open_cnt} | Done: {done_cnt}"


if __name__ == "__main__":
    mcp.run()