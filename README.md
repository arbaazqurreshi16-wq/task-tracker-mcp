# Task Tracker MCP Server

A Python Model Context Protocol (MCP) server built with `MCPServer` (`mcp` 2.x) and SQLite that allows AI assistants and MCP clients to manage tasks and read live task summaries.

## Capabilities

- **Tools**
  - `add_task(title, category="general")` — Creates a new task in SQLite (`tasks.db`) and returns its task ID.
  - `list_tasks(status="all")` — Lists tasks filtered by `'all'`, `'open'`, or `'done'`.
  - `complete_task(task_id)` — Updates a task's status to `'done'`.
- **Resources**
  - `tasks://summary` — Returns live counts of total, open, and completed tasks.

## Setup & Testing

1. Create and activate a virtual environment, then install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt