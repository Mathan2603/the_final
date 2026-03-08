"""JARVIS Memory Module - Long-term personal memory and timeline."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


class MemoryManager:
    """Manages persistent user memory and life log timeline."""

    def store(self, category: str, key: str, value: str, importance: float = 0.5) -> dict:
        """Store a memory entry."""
        mem_id = new_id()
        now = now_iso()
        with get_db() as db:
            existing = db.execute(
                "SELECT id FROM memory WHERE category = ? AND key = ?", (category, key)
            ).fetchone()
            if existing:
                db.execute(
                    "UPDATE memory SET value = ?, importance = ?, accessed_at = ?, access_count = access_count + 1 WHERE id = ?",
                    (value, importance, now, existing["id"])
                )
                mem_id = existing["id"]
            else:
                db.execute(
                    "INSERT INTO memory (id, category, key, value, importance, created_at, accessed_at, access_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (mem_id, category, key, value, importance, now, now, 0)
                )
        return {"id": mem_id, "category": category, "key": key, "value": value, "importance": importance}

    def recall(self, category: Optional[str] = None, key: Optional[str] = None, query: Optional[str] = None) -> list[dict]:
        """Recall memories by category, key, or search query."""
        with get_db() as db:
            if category and key:
                rows = db.execute("SELECT * FROM memory WHERE category = ? AND key = ?", (category, key)).fetchall()
            elif category:
                rows = db.execute("SELECT * FROM memory WHERE category = ? ORDER BY importance DESC", (category,)).fetchall()
            elif query:
                rows = db.execute("SELECT * FROM memory WHERE key LIKE ? OR value LIKE ? ORDER BY importance DESC",
                                  (f"%{query}%", f"%{query}%")).fetchall()
            else:
                rows = db.execute("SELECT * FROM memory ORDER BY importance DESC, accessed_at DESC LIMIT 50").fetchall()

            results = [dict(row) for row in rows]
            for r in results:
                db.execute("UPDATE memory SET accessed_at = ?, access_count = access_count + 1 WHERE id = ?",
                           (now_iso(), r["id"]))
            return results

    def get_all(self) -> list[dict]:
        """Get all memories grouped by category."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM memory ORDER BY category, importance DESC").fetchall()
            return [dict(row) for row in rows]

    def get_categories(self) -> list[str]:
        """Get all memory categories."""
        with get_db() as db:
            rows = db.execute("SELECT DISTINCT category FROM memory ORDER BY category").fetchall()
            return [row["category"] for row in rows]

    def delete(self, memory_id: str) -> bool:
        """Delete a memory."""
        with get_db() as db:
            db.execute("DELETE FROM memory WHERE id = ?", (memory_id,))
        return True

    def add_timeline_event(self, event_type: str, title: str, description: str = "", metadata: dict = None) -> dict:
        """Add an event to the life log timeline."""
        event_id = new_id()
        now = now_iso()
        with get_db() as db:
            db.execute(
                "INSERT INTO timeline (id, event_type, title, description, metadata, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                (event_id, event_type, title, description, json.dumps(metadata or {}), now)
            )
        return {
            "id": event_id, "event_type": event_type, "title": title,
            "description": description, "metadata": metadata or {}, "timestamp": now
        }

    def get_timeline(self, limit: int = 50, event_type: Optional[str] = None) -> list[dict]:
        """Get timeline events."""
        with get_db() as db:
            if event_type:
                rows = db.execute(
                    "SELECT * FROM timeline WHERE event_type = ? ORDER BY timestamp DESC LIMIT ?",
                    (event_type, limit)
                ).fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM timeline ORDER BY timestamp DESC LIMIT ?", (limit,)
                ).fetchall()
            return [{**dict(row), "metadata": json.loads(row["metadata"])} for row in rows]

    def clear_category(self, category: str) -> bool:
        """Clear all memories in a category."""
        with get_db() as db:
            db.execute("DELETE FROM memory WHERE category = ?", (category,))
        return True


memory_manager = MemoryManager()
