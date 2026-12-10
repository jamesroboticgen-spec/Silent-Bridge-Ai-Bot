import camera
import network
import socket
import time

# 1. Start ESP32-CAM SoftAP hotspot
ap = network.WLAN(network.AP_IF)
ap.active(False)
time.sleep(1)
ap.active(True)
ap.config(essid="SilentBridge_Cam", password="password123")

print("ESP32-CAM Hotspot Active!")
print("Connect your PC to: SilentBridge_Cam (Password: password123)")
print("Live Stream URL: http://192.168.4.1")

# 2. Initialize camera at HD (1280x720) with PSRAM
camera.init(0, format=camera.JPEG, framesize=camera.FRAME_HD, fb_location=camera.PSRAM)

# 3. Tune shutter speed (exposure), gain, and JPEG quality
# Lower aec_value = shorter exposure time (faster shutter, less motion blur)
# Lower quality number = higher image quality (0..63; 12 is high quality, 18-22 is faster over Wi-Fi)
try:
    camera.aec_mode(0)        # Disable auto exposure so manual shutter value sticks
    camera.aec_value(120)     # Try 80-250 depending on room lighting (lower = faster shutter)
    camera.agc_mode(1)        # Keep auto gain on to recover brightness in dim light
    camera.gainceiling(4)     # Cap max gain (0..6) to limit heavy sensor noise
    camera.quality(12)        # High quality; raise toward 18-20 if stream lags at HD
except AttributeError as e:
    print("Optional camera tuning method not supported in this build:", e)

# 4. Serve continuous MJPEG video
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('0.0.0.0', 80))
s.listen(1)

print("MJPEG Streaming Server running...")

while True:
    try:
        conn, addr = s.accept()
        print('Client connected from', addr)
        conn.recv(1024)

        conn.send(b'HTTP/1.1 200 OK\r\n')
        conn.send(b'Content-Type: multipart/x-mixed-replace; boundary=frame\r\n\r\n')

        while True:
            buf = camera.capture()
            if buf:
                conn.send(b'--frame\r\n')
                conn.send(b'Content-Type: image/jpeg\r\n')
                conn.send(b'Content-Length: ' + str(len(buf)).encode() + b'\r\n\r\n')
                conn.sendall(buf)
                conn.send(b'\r\n')
            time.sleep(0.01)
    except Exception as e:
        print('Stream closed or error:', e)
        try:
            conn.close()
        except Exception:
            pass