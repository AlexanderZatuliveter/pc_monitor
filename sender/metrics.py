import time

import psutil

from sender.config import ESTIMATED_MAX_MBPS, SAMPLE_INTERVAL_SEC
from sender.gpu import get_gpu_load
from sender.net_iface import get_active_network_interface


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
        disk_load = 0
        if self.prev_disk and current_disk and hasattr(current_disk, 'busy_time'):
            busy_delta_ms = current_disk.busy_time - self.prev_disk.busy_time
            disk_load = min(100, round((busy_delta_ms / (dt * 1000.0)) * 100))
        self.prev_disk = current_disk

        wifi_load = 0
        if self.wifi_iface:
            current_net = psutil.net_io_counters(pernic=True).get(self.wifi_iface)
            if self.prev_net and current_net:
                bytes_sent = current_net.bytes_sent - self.prev_net.bytes_sent
                bytes_recv = current_net.bytes_recv - self.prev_net.bytes_recv
                bytes_per_sec = (bytes_sent + bytes_recv) / dt
                mbps = (bytes_per_sec * 8) / 1_000_000
                calculated_load = (mbps / ESTIMATED_MAX_MBPS) * 100
                wifi_load = min(100, round(calculated_load))
                if bytes_per_sec > 5000 and wifi_load == 0:
                    wifi_load = 1
            self.prev_net = current_net

        self.prev_time = current_time

        return {
            'cpu': round(psutil.cpu_percent()),
            'gpu': get_gpu_load(),
            'ram': round(psutil.virtual_memory().percent),
            'disk': disk_load,
            'wifi': wifi_load,
        }
