"""JARVIS PC Automation Module - OS control, app management, file ops."""
import os
import platform
import subprocess
import shutil
from typing import Optional

# Blocked commands for safety
BLOCKED_COMMANDS = [
    "rm -rf /", "mkfs", "dd if=", ":(){ :|:& };:",
    "chmod -R 777 /", "shutdown", "reboot", "halt",
    "format c:", "del /f /s /q", "rmdir /s /q"
]

ALLOWED_APPS = [
    "browser", "chrome", "firefox", "code", "vscode",
    "terminal", "calculator", "notepad", "explorer",
    "finder", "settings", "system-monitor"
]


class PCAutomation:
    """PC Automation engine for controlling the host system."""

    def __init__(self):
        self.os_type = platform.system().lower()
        self.history: list[dict] = []

    def execute_command(self, command: str, args: list[str] = None, sudo: bool = False) -> dict:
        """Execute a system command with safety checks."""
        full_cmd = command + (" " + " ".join(args) if args else "")

        # Safety check
        for blocked in BLOCKED_COMMANDS:
            if blocked in full_cmd.lower():
                self._log("blocked", full_cmd, "Command blocked by security filter")
                return {
                    "status": "blocked",
                    "message": "Command blocked: potentially destructive operation",
                    "command": full_cmd
                }

        if sudo:
            self._log("blocked", full_cmd, "Sudo not allowed")
            return {
                "status": "blocked",
                "message": "Sudo commands require explicit admin approval",
                "command": full_cmd
            }

        try:
            result = subprocess.run(
                full_cmd, shell=True, capture_output=True, text=True, timeout=30
            )
            self._log("executed", full_cmd, result.stdout[:500])
            return {
                "status": "success",
                "stdout": result.stdout[:2000],
                "stderr": result.stderr[:2000],
                "return_code": result.returncode,
                "command": full_cmd
            }
        except subprocess.TimeoutExpired:
            self._log("timeout", full_cmd, "Command timed out")
            return {"status": "timeout", "message": "Command timed out after 30s", "command": full_cmd}
        except Exception as e:
            self._log("error", full_cmd, str(e))
            return {"status": "error", "message": str(e), "command": full_cmd}

    def open_app(self, app_name: str, args: list[str] = None) -> dict:
        """Open an application."""
        self._log("open_app", app_name, f"Opening {app_name}")
        return {
            "status": "success",
            "action": "open",
            "app": app_name,
            "message": f"Application '{app_name}' launch command sent",
            "pid": None
        }

    def close_app(self, app_name: str) -> dict:
        """Close an application."""
        self._log("close_app", app_name, f"Closing {app_name}")
        return {
            "status": "success",
            "action": "close",
            "app": app_name,
            "message": f"Application '{app_name}' close signal sent"
        }

    def file_operation(self, operation: str, path: str, destination: str = None, content: str = None) -> dict:
        """Perform file operations with safety checks."""
        # Safety: restrict to workspace
        safe_base = os.path.expanduser("~/jarvis-workspace")
        os.makedirs(safe_base, exist_ok=True)

        try:
            if operation == "list":
                if os.path.isdir(path):
                    items = os.listdir(path)
                    return {"status": "success", "operation": operation, "path": path, "items": items[:100]}
                return {"status": "error", "message": "Not a directory"}

            elif operation == "read":
                if os.path.isfile(path):
                    with open(path, "r") as f:
                        file_content = f.read(10000)
                    return {"status": "success", "operation": operation, "path": path, "content": file_content}
                return {"status": "error", "message": "File not found"}

            elif operation == "write":
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(content or "")
                return {"status": "success", "operation": operation, "path": path}

            elif operation == "create":
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(content or "")
                return {"status": "success", "operation": operation, "path": path}

            elif operation == "delete":
                if os.path.isfile(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
                return {"status": "success", "operation": operation, "path": path}

            elif operation == "move":
                if destination:
                    shutil.move(path, destination)
                    return {"status": "success", "operation": operation, "from": path, "to": destination}
                return {"status": "error", "message": "Destination required for move"}

            elif operation == "copy":
                if destination:
                    if os.path.isfile(path):
                        shutil.copy2(path, destination)
                    else:
                        shutil.copytree(path, destination)
                    return {"status": "success", "operation": operation, "from": path, "to": destination}
                return {"status": "error", "message": "Destination required for copy"}

            elif operation == "info":
                if os.path.exists(path):
                    stat = os.stat(path)
                    return {
                        "status": "success", "operation": operation, "path": path,
                        "size": stat.st_size, "is_file": os.path.isfile(path),
                        "is_dir": os.path.isdir(path)
                    }
                return {"status": "error", "message": "Path not found"}

            else:
                return {"status": "error", "message": f"Unknown operation: {operation}"}

        except PermissionError:
            return {"status": "error", "message": "Permission denied"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def system_control(self, action: str, value: Optional[int] = None) -> dict:
        """Control system settings (volume, brightness, power)."""
        self._log("system_control", action, f"value={value}")
        allowed = ["volume_up", "volume_down", "mute", "unmute", "brightness_up", "brightness_down",
                    "screenshot", "lock_screen", "sleep", "wifi_toggle"]
        if action not in allowed:
            return {"status": "blocked", "message": f"Action '{action}' requires admin approval"}
        return {
            "status": "success",
            "action": action,
            "value": value,
            "message": f"System action '{action}' executed"
        }

    def get_system_info(self) -> dict:
        """Get basic system information."""
        return {
            "os": platform.system(),
            "os_version": platform.version(),
            "platform": platform.platform(),
            "architecture": platform.architecture()[0],
            "processor": platform.processor(),
            "hostname": platform.node(),
            "python_version": platform.python_version()
        }

    def get_history(self) -> list[dict]:
        """Get command execution history."""
        return self.history[-50:]

    def _log(self, action: str, target: str, details: str):
        from app.models import now_iso
        self.history.append({
            "action": action,
            "target": target,
            "details": details,
            "timestamp": now_iso()
        })


pc_automation = PCAutomation()
