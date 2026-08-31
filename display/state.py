import time


class MetricsState:
    def __init__(self):
        self.stats = {'cpu': 0, 'gpu': 0, 'ram': 0, 'disk': 0, 'wifi': 0}
        self.last_received = 0

    def update(self, stats):
        self.stats = stats
        self.last_received = time.time()

    def is_connected(self, timeout_sec):
        return time.time() - self.last_received < timeout_sec
