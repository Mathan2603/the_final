"""JARVIS Notifications Module - Smart notification system."""
from app.database import get_db
from app.models import new_id, now_iso


class NotificationManager:
    """Manages smart notifications and alerts."""

    def create(self, ntype: str, title: str, message: str = "", priority: str = "normal") -> dict:
        """Create a notification."""
        notif_id = new_id()
        now = now_iso()
        with get_db() as db:
            db.execute(
                "INSERT INTO notifications (id, type, title, message, read, priority, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (notif_id, ntype, title, message, 0, priority, now)
            )
        return {
            "id": notif_id, "type": ntype, "title": title,
            "message": message, "read": False, "priority": priority, "created_at": now
        }

    def get_all(self, unread_only: bool = False) -> list[dict]:
        """Get all notifications."""
        with get_db() as db:
            if unread_only:
                rows = db.execute("SELECT * FROM notifications WHERE read = 0 ORDER BY created_at DESC").fetchall()
            else:
                rows = db.execute("SELECT * FROM notifications ORDER BY created_at DESC LIMIT 100").fetchall()
            return [{**dict(row), "read": bool(row["read"])} for row in rows]

    def mark_read(self, notif_id: str) -> bool:
        """Mark a notification as read."""
        with get_db() as db:
            db.execute("UPDATE notifications SET read = 1 WHERE id = ?", (notif_id,))
        return True

    def mark_all_read(self) -> bool:
        """Mark all notifications as read."""
        with get_db() as db:
            db.execute("UPDATE notifications SET read = 1")
        return True

    def delete(self, notif_id: str) -> bool:
        """Delete a notification."""
        with get_db() as db:
            db.execute("DELETE FROM notifications WHERE id = ?", (notif_id,))
        return True

    def get_unread_count(self) -> int:
        """Get count of unread notifications."""
        with get_db() as db:
            row = db.execute("SELECT COUNT(*) as count FROM notifications WHERE read = 0").fetchone()
            return row["count"] if row else 0


notification_manager = NotificationManager()
