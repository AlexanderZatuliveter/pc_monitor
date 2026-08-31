import math

from PIL import Image, ImageDraw, ImageFont

from display.config import (
    BACKGROUND_COLOR,
    BAR_X,
    DISCONNECTED_COLOR,
    FONT_LARGE_PATH,
    FONT_LARGE_SIZE,
    FONT_SMALL_PATH,
    FONT_SMALL_SIZE,
    LABEL_X,
    METRICS,
    NOT_USAGE_SQUARE,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    USAGE_SQUARE,
    WAITING_COLOR,
)


def load_fonts():
    try:
        font_large = ImageFont.truetype(FONT_LARGE_PATH, FONT_LARGE_SIZE)
        font_small = ImageFont.truetype(FONT_SMALL_PATH, FONT_SMALL_SIZE)
    except OSError:
        font_large = font_small = ImageFont.load_default()
    return font_large, font_small


def draw_usage_squares(draw_obj, y_pos: int, percentages: int, color: tuple[int, int, int], font):
    clamped_percentages = max(0, min(100, percentages))

    usage_count = math.ceil(clamped_percentages / 10)
    not_usage_count = 10 - usage_count

    progress_bar = USAGE_SQUARE * usage_count + NOT_USAGE_SQUARE * not_usage_count

    draw_obj.text(
        (BAR_X, y_pos),
        progress_bar,
        fill=color,
        font=font,
    )


def _fmt_temp(temp):
    if temp is None:
        return ' --'
    return f'{int(temp):>3}°'


def _fmt_total_gb(total_gb):
    if total_gb >= 10:
        return str(int(round(total_gb)))
    return f'{total_gb:.1f}'


def format_row(key, stats):
    if key == 'cpu':
        cpu = stats.get('cpu') or {}
        return f"CPU  {cpu.get('percent', 0):>3}% {_fmt_temp(cpu.get('temp'))}"
    if key == 'gpu':
        gpu = stats.get('gpu') or {}
        return f"GPU  {gpu.get('percent', 0):>3}% {_fmt_temp(gpu.get('temp'))}"
    if key == 'ram':
        ram = stats.get('ram') or {}
        used = ram.get('used_gb') or 0
        total = ram.get('total_gb') or 0
        return f"RAM   {used:.1f}GB/{_fmt_total_gb(total)}GB"
    if key == 'disk':
        disk = stats.get('disk') or {}
        return f"Disk {disk.get('busy_percent', 0):>3}% {disk.get('used_percent', 0):>3}%"
    wifi = stats.get('wifi') or {}
    return f"Wifi {wifi.get('mbps', 0):>3}M {wifi.get('quality', 0):>3}%"


def bar_percent(key, stats):
    if key == 'cpu':
        return (stats.get('cpu') or {}).get('percent', 0)
    if key == 'gpu':
        return (stats.get('gpu') or {}).get('percent', 0)
    if key == 'ram':
        ram = stats.get('ram') or {}
        total = ram.get('total_gb') or 0
        if total <= 0:
            return 0
        return min(100, round(((ram.get('used_gb') or 0) / total) * 100))
    if key == 'disk':
        return (stats.get('disk') or {}).get('busy_percent', 0)
    return (stats.get('wifi') or {}).get('quality', 0)


def render_frame(state, timeout_sec, font_large, font_small):
    img = Image.new('RGB', (SCREEN_WIDTH, SCREEN_HEIGHT), color=BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)

    if state.is_connected(timeout_sec):
        for key, color, y in METRICS:
            draw.text(
                (LABEL_X, y),
                format_row(key, state.stats),
                fill=color,
                font=font_large,
            )
            draw_usage_squares(
                draw_obj=draw,
                y_pos=y,
                percentages=bar_percent(key, state.stats),
                color=color,
                font=font_large,
            )
    else:
        draw.text((50, 120), 'PC DISCONNECTED', fill=DISCONNECTED_COLOR, font=font_large)
        draw.text(
            (60, 175),
            'Waiting for HTTP POST...',
            fill=WAITING_COLOR,
            font=font_small,
        )

    return img
