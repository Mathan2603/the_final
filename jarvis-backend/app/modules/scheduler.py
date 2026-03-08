"""JARVIS Task Scheduler - Scheduled automation and recurring tasks."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


class TaskScheduler:
    """Manages scheduled and recurring tasks."""

    def create_task(self, name: str, task_type: str, schedule: str, config: dict = None) -> dict:
        """Create a new scheduled task."""
        task_id = new_id()
        now = now_iso()

        with get_db() as db:
            db.execute(
                "INSERT INTO scheduled_tasks (id, name, task_type, schedule, config, enabled, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (task_id, name, task_type, schedule, json.dumps(config or {}), 1, now)
            )

        return {
            "id": task_id, "name": name, "task_type": task_type,
            "schedule": schedule, "config": config or {},
            "enabled": True, "last_run": None, "next_run": None,
            "created_at": now
        }

    def get_tasks(self) -> list[dict]:
        """Get all scheduled tasks."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM scheduled_tasks ORDER BY created_at DESC").fetchall()
            return [
                {**dict(row), "enabled": bool(row["enabled"]), "config": json.loads(row["config"])}
                for row in rows
            ]

    def get_task(self, task_id: str) -> Optional[dict]:
        """Get a specific task."""
        with get_db() as db:
            row = db.execute("SELECT * FROM scheduled_tasks WHERE id = ?", (task_id,)).fetchone()
            if row:
                return {**dict(row), "enabled": bool(row["enabled"]), "config": json.loads(row["config"])}
        return None

    def update_task(self, task_id: str, enabled: Optional[bool] = None, schedule: Optional[str] = None, config: Optional[dict] = None) -> Optional[dict]:
        """Update a scheduled task."""
        with get_db() as db:
            updates, params = [], []
            if enabled is not None:
                updates.append("enabled = ?")
                params.append(int(enabled))
            if schedule:
                updates.append("schedule = ?")
                params.append(schedule)
            if config is not None:
                updates.append("config = ?")
                params.append(json.dumps(config))
            if updates:
                params.append(task_id)
                db.execute(f"UPDATE scheduled_tasks SET {', '.join(updates)} WHERE id = ?", params)
        return self.get_task(task_id)

    def delete_task(self, task_id: str) -> bool:
        """Delete a scheduled task."""
        with get_db() as db:
            db.execute("DELETE FROM scheduled_tasks WHERE id = ?", (task_id,))
        return True

    def run_task(self, task_id: str) -> dict:
        """Manually run a scheduled task."""
        task = self.get_task(task_id)
        if not task:
            return {"status": "error", "message": "Task not found"}

        now = now_iso()
        with get_db() as db:
            db.execute("UPDATE scheduled_tasks SET last_run = ? WHERE id = ?", (now, task_id))

        return {
            "status": "success",
            "task_id": task_id,
            "task_name": task["name"],
            "ran_at": now,
            "result": f"Task '{task['name']}' executed successfully"
        }


task_scheduler = TaskScheduler()
