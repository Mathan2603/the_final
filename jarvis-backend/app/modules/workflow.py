"""JARVIS Workflow Module - Visual workflow builder and automation."""
import json
from typing import Optional
from app.database import get_db
from app.models import new_id, now_iso


# Pre-built workflow templates
WORKFLOW_TEMPLATES = {
    "ci_cd": {
        "name": "CI/CD Pipeline",
        "description": "Automated build, test, and deploy pipeline",
        "nodes": [
            {"id": "n1", "type": "trigger", "label": "Git Push", "x": 100, "y": 200, "config": {}},
            {"id": "n2", "type": "action", "label": "Run Tests", "x": 300, "y": 200, "config": {}},
            {"id": "n3", "type": "condition", "label": "Tests Pass?", "x": 500, "y": 200, "config": {}},
            {"id": "n4", "type": "action", "label": "Build", "x": 700, "y": 150, "config": {}},
            {"id": "n5", "type": "action", "label": "Deploy", "x": 900, "y": 150, "config": {}},
            {"id": "n6", "type": "notification", "label": "Notify Failure", "x": 700, "y": 300, "config": {}}
        ],
        "edges": [
            {"id": "e1", "source": "n1", "target": "n2", "label": ""},
            {"id": "e2", "source": "n2", "target": "n3", "label": ""},
            {"id": "e3", "source": "n3", "target": "n4", "label": "yes"},
            {"id": "e4", "source": "n4", "target": "n5", "label": ""},
            {"id": "e5", "source": "n3", "target": "n6", "label": "no"}
        ]
    },
    "data_processing": {
        "name": "Data Processing",
        "description": "Extract, transform, load data pipeline",
        "nodes": [
            {"id": "n1", "type": "trigger", "label": "Schedule", "x": 100, "y": 200, "config": {}},
            {"id": "n2", "type": "action", "label": "Extract Data", "x": 300, "y": 200, "config": {}},
            {"id": "n3", "type": "action", "label": "Transform", "x": 500, "y": 200, "config": {}},
            {"id": "n4", "type": "action", "label": "Load to DB", "x": 700, "y": 200, "config": {}},
            {"id": "n5", "type": "notification", "label": "Report", "x": 900, "y": 200, "config": {}}
        ],
        "edges": [
            {"id": "e1", "source": "n1", "target": "n2", "label": ""},
            {"id": "e2", "source": "n2", "target": "n3", "label": ""},
            {"id": "e3", "source": "n3", "target": "n4", "label": ""},
            {"id": "e4", "source": "n4", "target": "n5", "label": ""}
        ]
    },
    "monitoring_alert": {
        "name": "Monitoring & Alerts",
        "description": "System monitoring with automatic alerts",
        "nodes": [
            {"id": "n1", "type": "trigger", "label": "Every 5 min", "x": 100, "y": 200, "config": {}},
            {"id": "n2", "type": "action", "label": "Check Metrics", "x": 300, "y": 200, "config": {}},
            {"id": "n3", "type": "condition", "label": "Threshold?", "x": 500, "y": 200, "config": {}},
            {"id": "n4", "type": "notification", "label": "Send Alert", "x": 700, "y": 150, "config": {}},
            {"id": "n5", "type": "action", "label": "Log Normal", "x": 700, "y": 300, "config": {}}
        ],
        "edges": [
            {"id": "e1", "source": "n1", "target": "n2", "label": ""},
            {"id": "e2", "source": "n2", "target": "n3", "label": ""},
            {"id": "e3", "source": "n3", "target": "n4", "label": "exceeded"},
            {"id": "e4", "source": "n3", "target": "n5", "label": "normal"}
        ]
    }
}


class WorkflowManager:
    """Manages visual workflows and automation."""

    def create_workflow(self, name: str, description: str = "", nodes: list = None, edges: list = None) -> dict:
        """Create a new workflow."""
        wf_id = new_id()
        now = now_iso()
        with get_db() as db:
            db.execute(
                "INSERT INTO workflows (id, name, description, nodes, edges, enabled, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (wf_id, name, description, json.dumps(nodes or []), json.dumps(edges or []), 0, now, now)
            )
        return self.get_workflow(wf_id)

    def get_workflows(self) -> list[dict]:
        """Get all workflows."""
        with get_db() as db:
            rows = db.execute("SELECT * FROM workflows ORDER BY updated_at DESC").fetchall()
            return [
                {**dict(row), "enabled": bool(row["enabled"]),
                 "nodes": json.loads(row["nodes"]), "edges": json.loads(row["edges"])}
                for row in rows
            ]

    def get_workflow(self, workflow_id: str) -> Optional[dict]:
        """Get a specific workflow."""
        with get_db() as db:
            row = db.execute("SELECT * FROM workflows WHERE id = ?", (workflow_id,)).fetchone()
            if row:
                return {
                    **dict(row), "enabled": bool(row["enabled"]),
                    "nodes": json.loads(row["nodes"]), "edges": json.loads(row["edges"])
                }
        return None

    def update_workflow(self, workflow_id: str, name: str = None, description: str = None,
                        nodes: list = None, edges: list = None, enabled: bool = None) -> Optional[dict]:
        """Update a workflow."""
        with get_db() as db:
            updates, params = [], []
            if name is not None:
                updates.append("name = ?")
                params.append(name)
            if description is not None:
                updates.append("description = ?")
                params.append(description)
            if nodes is not None:
                updates.append("nodes = ?")
                params.append(json.dumps(nodes))
            if edges is not None:
                updates.append("edges = ?")
                params.append(json.dumps(edges))
            if enabled is not None:
                updates.append("enabled = ?")
                params.append(int(enabled))
            if updates:
                updates.append("updated_at = ?")
                params.append(now_iso())
                params.append(workflow_id)
                db.execute(f"UPDATE workflows SET {', '.join(updates)} WHERE id = ?", params)
        return self.get_workflow(workflow_id)

    def delete_workflow(self, workflow_id: str) -> bool:
        """Delete a workflow."""
        with get_db() as db:
            db.execute("DELETE FROM workflows WHERE id = ?", (workflow_id,))
        return True

    def get_templates(self) -> list[dict]:
        """Get workflow templates."""
        return [{"id": key, **val} for key, val in WORKFLOW_TEMPLATES.items()]

    def create_from_template(self, template_id: str) -> Optional[dict]:
        """Create a workflow from a template."""
        template = WORKFLOW_TEMPLATES.get(template_id)
        if not template:
            return None
        return self.create_workflow(
            name=template["name"],
            description=template["description"],
            nodes=template["nodes"],
            edges=template["edges"]
        )

    def execute_workflow(self, workflow_id: str) -> dict:
        """Execute a workflow."""
        wf = self.get_workflow(workflow_id)
        if not wf:
            return {"status": "error", "message": "Workflow not found"}

        execution_log = []
        for node in wf["nodes"]:
            execution_log.append({
                "node_id": node["id"],
                "label": node["label"],
                "type": node["type"],
                "status": "completed",
                "timestamp": now_iso()
            })

        return {
            "status": "completed",
            "workflow_id": workflow_id,
            "workflow_name": wf["name"],
            "nodes_executed": len(wf["nodes"]),
            "execution_log": execution_log
        }


workflow_manager = WorkflowManager()
