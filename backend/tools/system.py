
import platform
import socket
import time
from datetime import timedelta

import psutil


class EzraSystem:

    @staticmethod
    def get_cpu():
        return {
            "usage_percent": psutil.cpu_percent(interval=0.5),
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
        }

    @staticmethod
    def get_memory():
        memory = psutil.virtual_memory()

        return {
            "total_gib": round(memory.total / (1024 ** 3), 2),
            "used_gib": round(memory.used / (1024 ** 3), 2),
            "available_gib": round(
                memory.available / (1024 ** 3), 2
            ),
            "usage_percent": memory.percent,
        }

    @staticmethod
    def get_storage():
        disk = psutil.disk_usage("/")

        return {
            "total_gib": round(disk.total / (1024 ** 3), 2),
            "used_gib": round(disk.used / (1024 ** 3), 2),
            "free_gib": round(disk.free / (1024 ** 3), 2),
            "usage_percent": disk.percent,
        }

    @staticmethod
    def get_battery():
        battery = psutil.sensors_battery()

        if battery is None:
            return {
                "available": False,
                "message": "Battery information unavailable."
            }

        remaining = battery.secsleft

        return {
            "available": True,
            "percentage": battery.percent,
            "charging": battery.power_plugged,
            "time_remaining": (
                str(timedelta(seconds=remaining))
                if remaining >= 0
                else "Unknown"
            ),
        }

    @staticmethod
    def get_temperature():
        sensors = psutil.sensors_temperatures()
        temperatures = {}

        for name, entries in sensors.items():
            temperatures[name] = [
                {
                    "label": entry.label or name,
                    "temperature_c": entry.current,
                }
                for entry in entries
            ]

        return temperatures

    @staticmethod
    def get_uptime():
        seconds = int(time.time() - psutil.boot_time())
        return str(timedelta(seconds=max(0, seconds)))

    @staticmethod
    def get_os():
        return {
            "hostname": socket.gethostname(),
            "system": platform.system(),
            "distribution": platform.freedesktop_os_release().get(
                "PRETTY_NAME", "Unknown Linux"
            ),
            "kernel": platform.release(),
            "architecture": platform.machine(),
        }

    def get_system_status(self):
        return {
            "os": self.get_os(),
            "cpu": self.get_cpu(),
            "memory": self.get_memory(),
            "storage": self.get_storage(),
            "battery": self.get_battery(),
            "temperature": self.get_temperature(),
            "uptime": self.get_uptime(),
        }
