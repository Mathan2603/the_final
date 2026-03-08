"""JARVIS Security Module - Sandboxing, permissions, and safety."""
from app.database import get_db
from app.models import new_id, now_iso


# Dangerous operations that require approval
RESTRICTED_OPERATIONS = [
    "delete_system_file", "modify_system_config", "install_system_package",
    "access_network_admin", "modify_firewall", "execute_sudo",
    "format_disk", "modify_boot", "access_credentials",
    "shutdown_system", "modify_permissions"
]

# Blocked patterns
BLOCKED_PATTERNS = [
    "rm -rf /", ":(){ :|:& };:", "mkfs", "dd if=/dev",
    "chmod -R 777 /", "curl | sh", "wget | sh",
    "> /dev/sda", "mv / /dev/null"
]

SANDBOX_PATH = "~/jarvis-workspace"


class SecurityManager:
    """Manages security, permissions, and sandboxing."""

    def __init__(self):
        self.pending_approvals: dict[str, dict] = {}
        self.session_permissions: set[str] = set()

    def check_command(self, command: str) -> dict:
        """Check if a command is safe to execute."""
        lower = command.lower().strip()

        for pattern in BLOCKED_PATTERNS:
            if pattern in lower:
                self._audit_log("command_blocked", command, "blocked", f"Matched blocked pattern: {pattern}")
                return {
                    "allowed": False,
                    "reason": "Command blocked: matches dangerous pattern",
                    "risk_level": "critical"
                }

        for op in RESTRICTED_OPERATIONS:
            if op in lower:
                self._audit_log("command_restricted", command, "pending", f"Requires approval: {op}")
                return {
                    "allowed": False,
                    "reason": f"Operation requires explicit approval: {op}",
                    "risk_level": "high",
                    "requires_approval": True
                }

        self._audit_log("command_allowed", command, "allowed", "Passed security checks")
        return {"allowed": True, "reason": "Command passed all security checks", "risk_level": "low"}

    def check_file_access(self, path: str, operation: str) -> dict:
        """Check if file access is allowed."""
        import os
        abs_path = os.path.abspath(os.path.expanduser(path))

        restricted_paths = ["/etc/shadow", "/etc/passwd", "/boot", "/dev", "/proc/kcore"]
        for rp in restricted_paths:
            if abs_path.startswith(rp):
                self._audit_log("file_blocked", path, "blocked", f"Restricted path: {rp}")
                return {"allowed": False, "reason": f"Access to {rp} is restricted", "risk_level": "high"}

        if operation in ["delete", "write"] and abs_path.startswith("/etc"):
            return {"allowed": False, "reason": "Write operations to /etc require approval", "risk_level": "high"}

        return {"allowed": True, "reason": "File access permitted", "risk_level": "low"}

    def request_permission(self, action: str, resource: str, reason: str = "") -> dict:
        """Request permission for a restricted action."""
        perm_id = new_id()
        self.pending_approvals[perm_id] = {
            "id": perm_id,
            "action": action,
            "resource": resource,
            "reason": reason,
            "status": "pending",
            "created_at": now_iso()
        }
        self._audit_log("permission_requested", f"{action}:{resource}", "pending", reason)
        return self.pending_approvals[perm_id]

    def approve_permission(self, permission_id: str, approved: bool, reason: str = "") -> dict:
        """Approve or deny a permission request."""
        if permission_id not in self.pending_approvals:
            return {"status": "error", "message": "Permission request not found"}

        perm = self.pending_approvals[permission_id]
        perm["status"] = "approved" if approved else "denied"
        perm["decision_reason"] = reason
        perm["decided_at"] = now_iso()

        if approved:
            self.session_permissions.add(f"{perm['action']}:{perm['resource']}")

        status = "approved" if approved else "denied"
        self._audit_log("permission_decided", permission_id, status, reason)
        return perm

    def get_pending_approvals(self) -> list[dict]:
        """Get all pending permission requests."""
        return [p for p in self.pending_approvals.values() if p["status"] == "pending"]

    def get_audit_log(self, limit: int = 50) -> list[dict]:
        """Get security audit log."""
        with get_db() as db:
            rows = db.execute(
                "SELECT * FROM security_audit_log ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            ).fetchall()
            return [dict(row) for row in rows]

    def ethics_check(self, action: str, context: str = "") -> dict:
        """AI ethics and guardrails check."""
        harmful_keywords = [
            "hack", "exploit", "steal", "malware", "virus", "ransomware",
            "phishing", "ddos", "brute force", "keylogger", "spy"
        ]
        lower_action = action.lower()
        lower_context = context.lower()

        for keyword in harmful_keywords:
            if keyword in lower_action or keyword in lower_context:
                self._audit_log("ethics_blocked", action, "blocked", f"Harmful keyword: {keyword}")
                return {
                    "allowed": False,
                    "reason": "Action blocked by AI ethics guardrails: potentially harmful operation",
                    "risk_level": "critical"
                }

        return {
            "allowed": True,
            "reason": "Action passes ethics review",
            "risk_level": "low"
        }

    def _audit_log(self, action: str, resource: str, status: str, details: str):
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO security_audit_log (id, action, resource, status, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                    (new_id(), action, resource, status, details, now_iso())
                )
        except Exception:
            pass


security_manager = SecurityManager()
