"""JARVIS Monitoring Module - System metrics and task tracking."""
import psutil
import time
import os
from typing import Optional


class SystemMonitor:
    """Monitors system resources and running tasks."""

    def __init__(self):
        self.start_time = time.time()
        self.active_tasks: dict[str, dict] = {}

    def get_system_metrics(self) -> dict:
        """Get current system resource usage."""
        cpu = psutil.cpu_percent(interval=0.1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")

        return {
            "cpu_percent": cpu,
            "cpu_count": psutil.cpu_count(),
            "memory_percent": memory.percent,
            "memory_used_gb": round(memory.used / (1024**3), 2),
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "memory_available_gb": round(memory.available / (1024**3), 2),
            "disk_percent": disk.percent,
            "disk_used_gb": round(disk.used / (1024**3), 2),
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "disk_free_gb": round(disk.free / (1024**3), 2),
            "uptime_seconds": round(time.time() - self.start_time, 0),
            "load_average": list(os.getloadavg()) if hasattr(os, "getloadavg") else [0, 0, 0],
            "boot_time": psutil.boot_time()
        }

    def get_process_info(self) -> list[dict]:
        """Get top processes by resource usage."""
        processes = []
        for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
            try:
                info = proc.info
                if info["cpu_percent"] is not None and info["cpu_percent"] > 0:
                    processes.append({
                        "pid": info["pid"],
                        "name": info["name"],
                        "cpu_percent": info["cpu_percent"],
                        "memory_percent": round(info["memory_percent"] or 0, 2)
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return sorted(processes, key=lambda x: x["cpu_percent"], reverse=True)[:20]

    def get_network_info(self) -> dict:
        """Get network statistics."""
        net = psutil.net_io_counters()
        return {
            "bytes_sent": net.bytes_sent,
            "bytes_recv": net.bytes_recv,
            "packets_sent": net.packets_sent,
            "packets_recv": net.packets_recv,
            "connections": len(psutil.net_connections())
        }

    def add_task(self, task_id: str, name: str) -> dict:
        """Track an active task."""
        from app.models import now_iso
        task = {
            "id": task_id,
            "name": name,
            "status": "running",
            "progress": 0,
            "started_at": now_iso()
        }
        self.active_tasks[task_id] = task
        return task

    def update_task(self, task_id: str, status: str = None, progress: float = None) -> Optional[dict]:
        """Update task progress."""
        if task_id in self.active_tasks:
            if status:
                self.active_tasks[task_id]["status"] = status
            if progress is not None:
                self.active_tasks[task_id]["progress"] = progress
            return self.active_tasks[task_id]
        return None

    def complete_task(self, task_id: str) -> Optional[dict]:
        """Mark a task as complete."""
        if task_id in self.active_tasks:
            self.active_tasks[task_id]["status"] = "completed"
            self.active_tasks[task_id]["progress"] = 100
            return self.active_tasks.pop(task_id)
        return None

    def get_active_tasks(self) -> list[dict]:
        """Get all active tasks."""
        return list(self.active_tasks.values())

    def get_dashboard(self) -> dict:
        """Get full monitoring dashboard data."""
        return {
            "system": self.get_system_metrics(),
            "processes": self.get_process_info()[:10],
            "network": self.get_network_info(),
            "active_tasks": self.get_active_tasks(),
            "task_count": len(self.active_tasks)
        }


system_monitor = SystemMonitor()
