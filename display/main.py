import time
from http.server import HTTPServer
from threading import Thread

from display.config import FRAME_INTERVAL_SEC, HOST, PORT, TIMEOUT_SEC
from display.framebuffer import Framebuffer
from display.handler import make_handler
from display.render import load_fonts, render_frame
from display.state import MetricsState


def run():
    state = MetricsState()
    Thread(
        target=lambda: HTTPServer((HOST, PORT), make_handler(state)).serve_forever(),
        daemon=True,
    ).start()

    font_large, font_small = load_fonts()
    fb = Framebuffer()

    while True:
        img = render_frame(state, TIMEOUT_SEC, font_large, font_small)
        fb.write_image(img)
        time.sleep(FRAME_INTERVAL_SEC)


if __name__ == '__main__':
    run()
