"""JARVIS Plugin System - Extensible plugin architecture."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


# Built-in plugin catalog
PLUGIN_CATALOG = {
    "trading-bot": {
        "name": "Trading Bot",
        "description": "Automated trading with market analysis",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "finance"
    },
    "cloud-tools": {
        "name": "Cloud Tools",
        "description": "AWS, GCP, Azure management utilities",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "devops"
    },
    "automation-suite": {
        "name": "Automation Suite",
        "description": "Advanced workflow automation tools",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "automation"
    },
    "api-connector": {
        "name": "API Connector",
        "description": "Universal API integration framework",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "integration"
    },
    "data-pipeline": {
        "name": "Data Pipeline",
        "description": "ETL and data processing pipelines",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "data"
    },
    "security-scanner": {
        "name": "Security Scanner",
        "description": "Code and dependency vulnerability scanner",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "security"
    },
    "doc-generator": {
        "name": "Doc Generator",
        "description": "Automatic documentation generation",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "docs"
    },
    "test-framework": {
        "name": "Test Framework",
        "description": "Comprehensive testing toolkit",
        "version": "1.0.0",
        "author": "JARVIS",
        "category": "testing"
    }
}


class PluginManager:
    """Manages JARVIS plugins."""

    def install_plugin(self, name: str, source: str = "", config: dict = None) -> dict:
        """Install a plugin."""
        plugin_id = new_id()
        now = now_iso()

        catalog_info = PLUGIN_CATALOG.get(name.lower().replace(" ", "-"), {})
        description = catalog_info.get("description", f"Plugin: {name}")
        version = catalog_info.get("version", "1.0.0")
        author = catalog_info.get("author", "Community")

        with get_db() as db:
            db.execute(
                "INSERT INTO plugins (id, name, description, version, author, enabled, config, installed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (plugin_id, name, description, version, author, 1, json.dumps(config or {}), now)
            )

        return {
            "id": plugin_id,
            "name": name,
            "description": description,
            "version": version,
            "author": author,
            "enabled": True,
            "config": config or {},
            "installed_at": now
        }

    def get_plugins(self) -> list[dict]:
        """Get all installed plugins."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM plugins ORDER BY installed_at DESC").fetchall()
            return [
                {**dict(row), "enabled": bool(row["enabled"]), "config": json.loads(row["config"])}
                for row in rows
            ]

    def get_plugin(self, plugin_id: str) -> Optional[dict]:
        """Get a specific plugin."""
        with get_db() as db:
            row = db.execute("SELECT * FROM plugins WHERE id = ?", (plugin_id,)).fetchone()
            if row:
                return {**dict(row), "enabled": bool(row["enabled"]), "config": json.loads(row["config"])}
        return None

    def update_plugin(self, plugin_id: str, enabled: Optional[bool] = None, config: Optional[dict] = None) -> Optional[dict]:
        """Update plugin configuration."""
        with get_db() as db:
            updates = []
            params = []
            if enabled is not None:
                updates.append("enabled = ?")
                params.append(int(enabled))
            if config is not None:
                updates.append("config = ?")
                params.append(json.dumps(config))
            if updates:
                params.append(plugin_id)
                db.execute(f"UPDATE plugins SET {', '.join(updates)} WHERE id = ?", params)
        return self.get_plugin(plugin_id)

    def uninstall_plugin(self, plugin_id: str) -> bool:
        """Uninstall a plugin."""
        with get_db() as db:
            db.execute("DELETE FROM plugins WHERE id = ?", (plugin_id,))
        return True

    def get_catalog(self) -> list[dict]:
        """Get available plugins from catalog."""
        installed = {p["name"].lower() for p in self.get_plugins()}
        return [
            {**info, "id": key, "installed": info["name"].lower() in installed}
            for key, info in PLUGIN_CATALOG.items()
        ]


plugin_manager = PluginManager()
