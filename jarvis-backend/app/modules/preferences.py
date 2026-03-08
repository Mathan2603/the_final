"""JARVIS User Preferences Module - Store and manage user settings."""
import json
from typing import Any
from app.database import get_db


class PreferencesManager:
    """Manages user preferences and settings."""

    def get_preferences(self) -> dict:
        """Get all user preferences."""
        with get_db() as db:
            row = db.execute("SELECT * FROM user_preferences WHERE id = 'default'").fetchone()
            if row:
                prefs = dict(row)
                prefs["voice_enabled"] = bool(prefs["voice_enabled"])
                prefs["sidebar_collapsed"] = bool(prefs["sidebar_collapsed"])
                prefs["notifications_enabled"] = bool(prefs["notifications_enabled"])
                prefs["auto_save"] = bool(prefs["auto_save"])
                prefs["keyboard_shortcuts"] = json.loads(prefs["keyboard_shortcuts"])
                prefs["custom_settings"] = json.loads(prefs["custom_settings"])
                return prefs
            return {}

    def update_preferences(self, **kwargs: Any) -> dict:
        """Update user preferences."""
        with get_db() as db:
            updates, params = [], []
            bool_fields = {"voice_enabled", "sidebar_collapsed", "notifications_enabled", "auto_save"}
            json_fields = {"keyboard_shortcuts", "custom_settings"}

            for key, value in kwargs.items():
                if value is not None:
                    updates.append(f"{key} = ?")
                    if key in bool_fields:
                        params.append(int(value))
                    elif key in json_fields:
                        params.append(json.dumps(value))
                    else:
                        params.append(value)

            if updates:
                db.execute(f"UPDATE user_preferences SET {', '.join(updates)} WHERE id = 'default'", params)

        return self.get_preferences()

    def reset_preferences(self) -> dict:
        """Reset preferences to defaults."""
        with get_db() as db:
            db.execute("DELETE FROM user_preferences WHERE id = 'default'")
            db.execute("INSERT INTO user_preferences (id) VALUES ('default')")
        return self.get_preferences()

    def export_preferences(self) -> str:
        """Export preferences as JSON string."""
        return json.dumps(self.get_preferences(), indent=2)

    def import_preferences(self, data: str) -> dict:
        """Import preferences from JSON string."""
        prefs = json.loads(data)
        prefs.pop("id", None)
        return self.update_preferences(**prefs)


preferences_manager = PreferencesManager()
