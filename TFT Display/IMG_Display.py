from machine import Pin, SPI
import st7735

spi = SPI(2, baudrate=20000000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(23))
tft = st7735.ST7735(spi, Pin(5), Pin(2), Pin(4), width=128, height=160)

with open("image.rgb565", "rb") as f:
    tft.blit_rgb565(0, 0, 128, 160, f.read())

print("Displayed image!")