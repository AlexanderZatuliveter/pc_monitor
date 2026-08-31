import time

import psutil

from sender.config import CPU_TEMP_SENSOR_PRIORITY, SAMPLE_INTERVAL_SEC
from sender.gpu import get_gpu_stats
from sender.net_iface import get_active_network_interface, get_wifi_quality


def get_cpu_temp():
    try:
        sensors = psutil.sensors_temperatures() or {}
    except Exception:
        return None

    for name in CPU_TEMP_SENSOR_PRIORITY:
        entries = sensors.get(name)
        if entries:
            current = entries[0].current
            if current is not None:
                return round(current)

    for entries in sensors.values():
        if not entries:
            continue
        current = entries[0].current
        if current is not None:
            return round(current)
    return None


def ram_gb(bytes_val):
    return bytes_val / (1024 ** 3)


class MetricsCollector:
    def __init__(self):
        self.wifi_iface = None
        self.prev_time = time.time()
        self.prev_disk = psutil.disk_io_counters()
        self.prev_net = None

        psutil.cpu_percent()
        time.sleep(SAMPLE_INTERVAL_SEC)

    def sample(self):
        if not self.wifi_iface:
            self.wifi_iface = get_active_network_interface()

        current_time = time.time()
        dt = current_time - self.prev_time
        if dt <= 0:
            dt = 1.0

        current_disk = psutil.disk_io_counters()
        disk_busy = 0
        if self.prev_disk and current_disk and hasattr(current_disk, 'busy_time'):
            busy_delta_ms = current_disk.busy_time - self.prev_disk.busy_time
            disk_busy = min(100, round((busy_delta_ms / (dt * 1000.0)) * 100))
        self.prev_disk = current_disk

        wifi_mbps = 0
        if self.wifi_iface:
            current_net = psutil.net_io_counters(pernic=True).get(self.wifi_iface)
            if self.prev_net and current_net:
                bytes_sent = current_net.bytes_sent - self.prev_net.bytes_sent
                bytes_recv = current_net.bytes_recv - self.prev_net.bytes_recv
                bytes_per_sec = (bytes_sent + bytes_recv) / dt
                wifi_mbps = round((bytes_per_sec * 8) / 1_000_000)
            self.prev_net = current_net

        self.prev_time = current_time

        mem = psutil.virtual_memory()
        gpu_percent, gpu_temp = get_gpu_stats()
        disk_used = round(psutil.disk_usage('/').percent)

        return {
            'cpu': {'percent': round(psutil.cpu_percent()), 'temp': get_cpu_temp()},
            'gpu': {'percent': gpu_percent, 'temp': gpu_temp},
            'ram': {
                'used_gb': round(ram_gb(mem.used), 1),
                'total_gb': round(ram_gb(mem.total), 1),
            },
            'disk': {'busy_percent': disk_busy, 'used_percent': disk_used},
            'wifi': {
                'mbps': wifi_mbps,
                'quality': get_wifi_quality(self.wifi_iface),
            },
        }
