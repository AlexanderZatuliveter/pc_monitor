import time


DEFAULT_STATS = {
    'cpu': {'percent': 0, 'temp': None},
    'gpu': {'percent': 0, 'temp': None},
    'ram': {'used_gb': 0.0, 'total_gb': 0.0},
    'disk': {'busy_percent': 0, 'used_percent': 0},
    'wifi': {'mbps': 0, 'quality': 0},
}


class MetricsState:
    def __init__(self):
        self.stats = dict(DEFAULT_STATS)
        self.last_received = 0

    def update(self, stats):
        self.stats = stats
        self.last_received = time.time()

    def is_connected(self, timeout_sec):
        return time.time() - self.last_received < timeout_sec
