"""JARVIS Multi-Device Module - Control phones, servers, IoT, home automation."""
from typing import Optional
from app.models import now_iso


class MultiDeviceManager:
    """Manages multiple connected devices."""

    def __init__(self):
        self.devices: dict[str, dict] = {
            "local-pc": {
                "id": "local-pc", "name": "Local PC", "type": "desktop",
                "status": "online", "ip": "127.0.0.1",
                "capabilities": ["execute", "file_ops", "automation"],
                "last_seen": now_iso()
            }
        }

    def register_device(self, name: str, device_type: str, ip: str = None) -> dict:
        """Register a new device."""
        import uuid
        device_id = str(uuid.uuid4())[:8]
        device = {
            "id": device_id, "name": name, "type": device_type,
            "status": "pending", "ip": ip,
            "capabilities": self._get_capabilities(device_type),
            "registered_at": now_iso(),
            "last_seen": now_iso()
        }
        self.devices[device_id] = device
        return device

    def get_devices(self) -> list[dict]:
        """Get all registered devices."""
        return list(self.devices.values())

    def get_device(self, device_id: str) -> Optional[dict]:
        """Get a specific device."""
        return self.devices.get(device_id)

    def send_command(self, device_id: str, command: str, args: dict = None) -> dict:
        """Send a command to a device."""
        device = self.devices.get(device_id)
        if not device:
            return {"status": "error", "message": "Device not found"}

        if device["status"] != "online":
            return {"status": "error", "message": f"Device '{device['name']}' is {device['status']}"}

        return {
            "status": "sent",
            "device_id": device_id,
            "device_name": device["name"],
            "command": command,
            "args": args or {},
            "response": f"Command '{command}' sent to {device['name']}",
            "timestamp": now_iso()
        }

    def update_device_status(self, device_id: str, status: str) -> Optional[dict]:
        """Update device status."""
        if device_id in self.devices:
            self.devices[device_id]["status"] = status
            self.devices[device_id]["last_seen"] = now_iso()
            return self.devices[device_id]
        return None

    def remove_device(self, device_id: str) -> bool:
        """Remove a device."""
        if device_id in self.devices and device_id != "local-pc":
            del self.devices[device_id]
            return True
        return False

    def _get_capabilities(self, device_type: str) -> list[str]:
        caps = {
            "desktop": ["execute", "file_ops", "automation", "monitoring"],
            "phone": ["notifications", "messaging", "location"],
            "server": ["execute", "deploy", "monitoring", "file_ops"],
            "iot": ["sensor_read", "actuator_control", "status"],
            "home_automation": ["lights", "thermostat", "locks", "cameras"]
        }
        return caps.get(device_type, ["basic"])

    def get_device_types(self) -> list[dict]:
        """Get supported device types."""
        return [
            {"type": "desktop", "description": "Desktop/Laptop computer"},
            {"type": "phone", "description": "Smartphone"},
            {"type": "server", "description": "Remote server"},
            {"type": "iot", "description": "IoT device"},
            {"type": "home_automation", "description": "Home automation system"}
        ]


multi_device_manager = MultiDeviceManager()
