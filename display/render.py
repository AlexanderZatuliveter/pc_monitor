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


def render_frame(state, timeout_sec, font_large, font_small):
    img = Image.new('RGB', (SCREEN_WIDTH, SCREEN_HEIGHT), color=BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)

    if state.is_connected(timeout_sec):
        for key, label, color, y in METRICS:
            val = state.stats.get(key, 0)
            draw.text(
                (LABEL_X, y),
                f"{label} {val:>3}%",
                fill=color,
                font=font_large,
            )
            draw_usage_squares(
                draw_obj=draw,
                y_pos=y,
                percentages=val,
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
