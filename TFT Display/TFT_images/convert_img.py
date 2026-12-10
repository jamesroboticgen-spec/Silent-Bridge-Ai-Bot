from PIL import Image

input_file = "RGB.png"
output_file = "image.rgb565"

img = Image.open(input_file).convert("RGB")
img = img.resize((128, 160), Image.Resampling.LANCZOS)

out = bytearray(128 * 160 * 2)
idx = 0
for r, g, b in img.getdata():
    # Blue is right; swap R and G -> send (b, g, r)
    c = ((b & 0xF8) << 8) | ((g & 0xFC) << 3) | (r >> 3)
    out[idx] = (c >> 8) & 0xFF
    out[idx + 1] = c & 0xFF
    idx += 2

with open(output_file, "wb") as f:
    f.write(out)

print("Converted:", input_file, "->", output_file, f"({len(out)} bytes)")