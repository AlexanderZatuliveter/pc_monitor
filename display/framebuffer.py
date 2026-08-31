from display.config import DEFAULT_BPP, FB_BPP_PATH, FB_DEVICE


def read_bits_per_pixel():
    try:
        with open(FB_BPP_PATH, 'r') as f:
            return int(f.read().strip())
    except Exception:
        return DEFAULT_BPP


class Framebuffer:
    def __init__(self, device=FB_DEVICE):
        self.bpp = read_bits_per_pixel()
        self._fb = open(device, 'wb')

    def write_image(self, img):
        if self.bpp == 16:
            raw_bytes = img.convert('RGB;16').tobytes()
        elif self.bpp == 32:
            raw_bytes = img.convert('RGBA').tobytes('raw', 'BGRA')
        else:
            raw_bytes = img.tobytes()

        self._fb.seek(0)
        self._fb.write(raw_bytes)
        self._fb.flush()

    def close(self):
        self._fb.close()
