from machine import Pin, SPI
import time
import st7735

spi = SPI(2, baudrate=20000000, polarity=0, phase=0, sck=Pin(18), mosi=Pin(23))
tft = st7735.ST7735(spi, Pin(5), Pin(2), Pin(4), width=128, height=160)

for name, col in [("RED", st7735.RED), ("GREEN", st7735.GREEN), ("BLUE", st7735.BLUE)]:
    tft.fill(col)
    tft.text(name, 10, 70, st7735.WHITE, col)
    print("Showing:", name)
    time.sleep(2)