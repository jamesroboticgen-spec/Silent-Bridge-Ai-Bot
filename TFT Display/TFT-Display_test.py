from machine import Pin, SPI
import time
import st7735

spi = SPI(2, baudrate=20000000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(23))
cs = Pin(5)
dc = Pin(2)
rst = Pin(4)

tft = st7735.ST7735(spi, cs, dc, rst, width=128, height=160)

tft.fill(st7735.BLACK)
time.sleep_ms(300)

tft.fill_rect(10, 15, 108, 24, st7735.BLUE)
tft.text("ESP32 + TFT", 18, 23, st7735.WHITE, st7735.BLUE)
tft.text("MicroPython OK", 10, 55, st7735.GREEN, st7735.BLACK)
tft.text("OBO PLAY", 10, 75, st7735.YELLOW, st7735.BLACK)

print("Done!")