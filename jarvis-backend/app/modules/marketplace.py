"""JARVIS Marketplace Module - Agent and module marketplace."""
from typing import Optional
from app.database import get_db


MARKETPLACE_CATALOG = [
    {
        "id": "agent-web-scraper", "name": "Web Scraper Agent", "description": "Advanced web scraping and data extraction",
        "category": "data", "version": "2.1.0", "author": "JARVIS Community", "downloads": 1500, "rating": 4.5
    },
    {
        "id": "agent-trading", "name": "Trading Bot Agent", "description": "Automated stock and crypto trading analysis",
        "category": "finance", "version": "1.5.0", "author": "FinTech Labs", "downloads": 2300, "rating": 4.2
    },
    {
        "id": "agent-devops", "name": "DevOps Agent", "description": "CI/CD pipeline management and monitoring",
        "category": "devops", "version": "3.0.0", "author": "CloudOps", "downloads": 3100, "rating": 4.7
    },
    {
        "id": "agent-nlp", "name": "NLP Toolkit Agent", "description": "Natural language processing and text analysis",
        "category": "ai", "version": "2.0.0", "author": "AI Research", "downloads": 1800, "rating": 4.4
    },
    {
        "id": "agent-home-auto", "name": "Home Automation Agent", "description": "Smart home device control and automation",
        "category": "iot", "version": "1.2.0", "author": "SmartHome Inc", "downloads": 950, "rating": 4.1
    },
    {
        "id": "agent-security", "name": "Security Audit Agent", "description": "Automated security scanning and vulnerability detection",
        "category": "security", "version": "2.3.0", "author": "SecureCode", "downloads": 2750, "rating": 4.6
    },
    {
        "id": "agent-email", "name": "Email Assistant Agent", "description": "Smart email management and auto-replies",
        "category": "productivity", "version": "1.8.0", "author": "ProductiveAI", "downloads": 4200, "rating": 4.3
    },
    {
        "id": "agent-database", "name": "Database Admin Agent", "description": "Database management, optimization, and monitoring",
        "category": "data", "version": "2.5.0", "author": "DataOps", "downloads": 1650, "rating": 4.5
    }
]


class MarketplaceManager:
    """Manages the agent marketplace."""

    def get_catalog(self, category: Optional[str] = None, search: Optional[str] = None) -> list[dict]:
        """Get marketplace catalog."""
        # Get installed agents
        with get_db() as db:
            installed = db.execute("SELECT id FROM marketplace_agents WHERE installed = 1").fetchall()
            installed_ids = {row["id"] for row in installed}

        results = MARKETPLACE_CATALOG
        if category:
            results = [a for a in results if a["category"] == category]
        if search:
            lower_search = search.lower()
            results = [a for a in results if lower_search in a["name"].lower() or lower_search in a["description"].lower()]

        return [{**a, "installed": a["id"] in installed_ids} for a in results]

    def install_agent(self, agent_id: str) -> dict:
        """Install an agent from marketplace."""
        agent = next((a for a in MARKETPLACE_CATALOG if a["id"] == agent_id), None)
        if not agent:
            return {"status": "error", "message": "Agent not found in marketplace"}

        with get_db() as db:
            existing = db.execute("SELECT id FROM marketplace_agents WHERE id = ?", (agent_id,)).fetchone()
            if existing:
                db.execute("UPDATE marketplace_agents SET installed = 1 WHERE id = ?", (agent_id,))
            else:
                db.execute(
                    "INSERT INTO marketplace_agents (id, name, description, category, version, author, downloads, rating, installed) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (agent_id, agent["name"], agent["description"], agent["category"],
                     agent["version"], agent["author"], agent["downloads"], agent["rating"], 1)
                )

        return {"status": "success", "agent": {**agent, "installed": True}, "message": f"Agent '{agent['name']}' installed successfully"}

    def uninstall_agent(self, agent_id: str) -> dict:
        """Uninstall an agent."""
        with get_db() as db:
            db.execute("UPDATE marketplace_agents SET installed = 0 WHERE id = ?", (agent_id,))
        return {"status": "success", "message": "Agent uninstalled"}

    def get_installed(self) -> list[dict]:
        """Get all installed agents."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM marketplace_agents WHERE installed = 1").fetchall()
            return [dict(row) for row in rows]

    def get_categories(self) -> list[str]:
        """Get all marketplace categories."""
        return list(set(a["category"] for a in MARKETPLACE_CATALOG))


marketplace_manager = MarketplaceManager()
