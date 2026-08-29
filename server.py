import json
import math
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from PIL import Image, ImageDraw, ImageFont

# Загрузка системных шрифтов DejaVu
try:
    font_large = ImageFont.truetype(
        '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 28.25
    )
    font_small = ImageFont.truetype(
        '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 22
    )
except OSError:
    font_large = font_small = ImageFont.load_default()

stats = {'cpu': 0, 'gpu': 0, 'ram': 0, 'disk': 0, 'wifi': 0}
last_received = 0


# Класс обработки входящих HTTP POST запросов
class MetricsHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        global stats, last_received
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            stats = json.loads(post_data.decode('utf-8'))
            last_received = time.time()
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        except Exception:
            self.send_response(400)
            self.end_headers()

    def log_message(self, format, *args):
        return


# Запуск HTTP сервера в фоновом потоке
Thread(
    target=lambda: HTTPServer(('0.0.0.0', 5000), MetricsHandler).serve_forever(),
    daemon=True,
).start()

TIMEOUT_SEC = 3

# Автоопределение глубины цвета /dev/fb0 (16-bit или 32-bit)
bpp = 32
try:
    with open('/sys/class/graphics/fb0/bits_per_pixel', 'r') as f:
        bpp = int(f.read().strip())
except Exception:
    pass

# Открываем фреймбуфер на запись
fb = open('/dev/fb0', 'wb')

usage_square = '■'
not_usage_square = '□'


def draw_usage_squares(draw_obj, y_pos: int, percentages: int, color: tuple[int, int, int], font):
    clamped_percentages = max(0, min(100, percentages))

    usage_count = math.ceil(clamped_percentages / 10)
    not_usage_count = 10 - usage_count

    progress_bar = usage_square * usage_count + not_usage_square * not_usage_count

    draw_obj.text(
        (260, y_pos),
        progress_bar,
        fill=color,
        font=font,
)


while True:
    # Создаем новый холст 480x320
    img = Image.new('RGB', (480, 320), color=(18, 20, 28))
    draw = ImageDraw.Draw(img)
    metrics = [
        ('cpu', 'CPU: ', (100, 140, 239), 45),
        ('gpu', 'GPU: ', (207, 98, 77), 95),
        ('ram', 'RAM: ', (126, 171, 239), 145),
        ('disk', 'Disk:', (70, 169, 116), 195),
        ('wifi', 'WiFi:', (190, 126, 190), 245),
    ]

    # Если данные с ПК поступают
    if time.time() - last_received < TIMEOUT_SEC:
        # Список отрисовываемых метрик: (ключ, заголовок, цвет, y-координата)
        for key, label, color, y in metrics:
            val = stats.get(key, 0)
            # Текстовое значение процента
            draw.text(
                (30, y),
                f"{label} {val:>3}%",
                fill=color,
                font=font_large
            )

            # Шкала из квадратов напротив текста
            draw_usage_squares(
                draw_obj=draw,
                y_pos=y,
                percentages=val,
                color=color,
                font=font_large
            )
    else:
        draw.text((50, 120), 'PC DISCONNECTED', fill=(75, 75, 255), font=font_large)
        draw.text(
            (60, 175),
            'Waiting for HTTP POST...',
            fill=(120, 120, 120),
            font=font_small,
        )

    # Подготовка байтов для записи в фреймбуфер
    if bpp == 16:
        raw_bytes = img.convert('RGB;16').tobytes()
    elif bpp == 32:
        raw_bytes = img.convert('RGBA').tobytes('raw', 'BGRA')
    else:
        raw_bytes = img.tobytes()

    # Вывод изображения в /dev/fb0
    fb.seek(0)
    fb.write(raw_bytes)
    fb.flush()

    time.sleep(0.05)
