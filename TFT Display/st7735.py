import time
import framebuf

# RGB565 color helpers (byte-swapped for SPI, rotated R->B, G->R, B->G for this panel)
def color565(r, g, b):
    c = ((b & 0xF8) << 8) | ((g & 0xFC) << 3) | (r >> 3)
    return ((c & 0xFF) << 8) | (c >> 8)

BLACK   = color565(0, 0, 0)
WHITE   = color565(255, 255, 255)
RED     = color565(255, 0, 0)
GREEN   = color565(0, 255, 0)
BLUE    = color565(0, 0, 255)
YELLOW  = color565(255, 255, 0)
CYAN    = color565(0, 255, 255)
MAGENTA = color565(255, 0, 255)


class ST7735:
    def __init__(self, spi, cs, dc, rst, width=128, height=160, x_offset=0, y_offset=0):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.width = width
        self.height = height
        self.x_offset = x_offset
        self.y_offset = y_offset

        self.cs.init(self.cs.OUT, value=1)
        self.dc.init(self.dc.OUT, value=0)
        if self.rst is not None:
            self.rst.init(self.rst.OUT, value=1)

        self.reset()
        self._init_display()

    def reset(self):
        if self.rst is not None:
            self.rst.value(0)
            time.sleep_ms(50)
            self.rst.value(1)
            time.sleep_ms(120)

    def _cmd(self, cmd, data=None):
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(bytearray([cmd]))
        if data is not None and len(data) > 0:
            self.dc.value(1)
            self.spi.write(data)
        self.cs.value(1)

    def _init_display(self):
        self._cmd(0x01)  # SWRESET
        time.sleep_ms(150)
        self._cmd(0x11)  # SLPOUT
        time.sleep_ms(150)

        # Frame rate control (normal mode)
        self._cmd(0xB1, bytearray([0x01, 0x2C, 0x2D]))
        self._cmd(0xB2, bytearray([0x01, 0x2C, 0x2D]))
        self._cmd(0xB3, bytearray([0x01, 0x2C, 0x2D, 0x01, 0x2C, 0x2D]))

        # Power control
        self._cmd(0xC0, bytearray([0xA2, 0x02, 0x84]))
        self._cmd(0xC1, bytearray([0xC5]))
        self._cmd(0xC2, bytearray([0x0A, 0x00]))
        self._cmd(0xC3, bytearray([0x8A, 0x2A]))
        self._cmd(0xC4, bytearray([0x8A, 0xEE]))
        self._cmd(0xC5, bytearray([0x0E]))

        # RGB565 pixel format
        self._cmd(0x3A, bytearray([0x05]))

        # Memory access control (MADCTL)
        self._cmd(0x36, bytearray([0xC8]))

        self._cmd(0x29)  # DISPON
        time.sleep_ms(100)

    def set_window(self, x0, y0, x1, y1):
        x0 += self.x_offset
        x1 += self.x_offset
        y0 += self.y_offset
        y1 += self.y_offset

        self._cmd(0x2A, bytearray([x0 >> 8, x0 & 0xFF, x1 >> 8, x1 & 0xFF]))
        self._cmd(0x2B, bytearray([y0 >> 8, y0 & 0xFF, y1 >> 8, y1 & 0xFF]))
        self._cmd(0x2C)

    def fill(self, color):
        self.fill_rect(0, 0, self.width, self.height, color)

    def fill_rect(self, x, y, w, h, color):
        if x >= self.width or y >= self.height or w <= 0 or h <= 0:
            return
        if x < 0:
            w += x
            x = 0
        if y < 0:
            h += y
            y = 0
        w = min(w, self.width - x)
        h = min(h, self.height - y)

        self.set_window(x, y, x + w - 1, y + h - 1)
        pixel = bytes([color >> 8, color & 0xFF])
        chunk = pixel * min(w * h, 512)
        total = w * h * 2

        self.cs.value(0)
        self.dc.value(1)
        while total > 0:
            to_send = min(total, len(chunk))
            self.spi.write(chunk[:to_send] if to_send < len(chunk) else chunk)
            total -= to_send
        self.cs.value(1)

    def text(self, text_str, x, y, color=WHITE, bg=BLACK):
        w = max(8, len(text_str) * 8)
        h = 8
        buf = bytearray(w * h * 2)
        fb = framebuf.FrameBuffer(buf, w, h, framebuf.RGB565)
        fb.fill(bg)
        fb.text(text_str, 0, 0, color)

        self.set_window(x, y, x + w - 1, y + h - 1)
        self.cs.value(0)
        self.dc.value(1)
        self.spi.write(buf)
        self.cs.value(1)

    def blit_rgb565(self, x, y, w, h, data, chunk_size=1024):
        if x >= self.width or y >= self.height or w <= 0 or h <= 0:
            return
        self.set_window(x, y, x + w - 1, y + h - 1)
        self.cs.value(0)
        self.dc.value(1)
        mv = memoryview(data)
        total = len(mv)
        pos = 0
        while pos < total:
            end = min(pos + chunk_size, total)
            self.spi.write(mv[pos:end])
            pos = end
        self.cs.value(1)