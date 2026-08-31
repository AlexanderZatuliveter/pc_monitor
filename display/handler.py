import json
from http.server import BaseHTTPRequestHandler

from display.state import MetricsState


def make_handler(state: MetricsState):
    class MetricsHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            try:
                state.update(json.loads(post_data.decode('utf-8')))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'OK')
            except Exception:
                self.send_response(400)
                self.end_headers()

        def log_message(self, format, *args):
            return

    return MetricsHandler
