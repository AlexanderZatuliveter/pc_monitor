HOST = '0.0.0.0'
PORT = 5000
TIMEOUT_SEC = 3
FRAME_INTERVAL_SEC = 0.05

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 320
BACKGROUND_COLOR = (18, 20, 28)

FONT_LARGE_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
FONT_SMALL_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONT_LARGE_SIZE = 28.25
FONT_SMALL_SIZE = 22

FB_BPP_PATH = '/sys/class/graphics/fb0/bits_per_pixel'
FB_DEVICE = '/dev/fb0'
DEFAULT_BPP = 32

USAGE_SQUARE = '■'
NOT_USAGE_SQUARE = '□'
BAR_X = 260
LABEL_X = 30

DISCONNECTED_COLOR = (75, 75, 255)
WAITING_COLOR = (120, 120, 120)

METRICS = [
    ('cpu', 'CPU: ', (100, 140, 239), 45),
    ('gpu', 'GPU: ', (207, 98, 77), 95),
    ('ram', 'RAM: ', (126, 171, 239), 145),
    ('disk', 'Disk:', (70, 169, 116), 195),
    ('wifi', 'WiFi:', (190, 126, 190), 245),
]
