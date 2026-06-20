import cv2
import serial
import time
from ultralytics import YOLO

# ---------- Serial Setup ----------
SERIAL_PORT = "COM5"      # CHANGE THIS to your ESP32's actual port
BAUD_RATE = 115200

ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
time.sleep(2)  # wait for ESP32 to reset after serial port opens

last_state = None  # tracks last sent signal to avoid spamming serial

# Load model
model = YOLO("yolov8n.pt")

# Open webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()

    if not ret:
        break

    frame_center = frame.shape[1] // 2

    left_count = 0
    right_count = 0

    # Detect only vehicles
    results = model(
        frame,
        classes=[2, 3, 5, 7],  # car, motorcycle, bus, truck
        conf=0.4,
        imgsz=320,
        verbose=False
    )

    for box in results[0].boxes:

        x1, y1, x2, y2 = map(int, box.xyxy[0])

        # Center point
        cx = (x1 + x2) // 2
        cy = (y1 + y2) // 2

        # Count lane
        if cx < frame_center:
            left_count += 1
            color = (0, 255, 0)
        else:
            right_count += 1
            color = (255, 0, 0)

        # Draw box
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

        # Draw center point
        cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)

    # Lane divider
    cv2.line(
        frame,
        (frame_center, 0),
        (frame_center, frame.shape[0]),
        (0, 255, 255),
        2
    )

    # ---------- Traffic Decision ----------
    if left_count > right_count:
        signal = "LEFT GREEN"
        current_state = "L"
    elif right_count > left_count:
        signal = "RIGHT GREEN"
        current_state = "R"
    else:
        signal = "EQUAL TRAFFIC"
        current_state = "E"

    # Send to ESP32 only if state changed (avoids flooding serial buffer)
    if current_state != last_state:
        ser.write(current_state.encode())
        last_state = current_state
        print(f"Sent to ESP32: {current_state}")

    # Display counts
    cv2.putText(
        frame,
        f"Left Lane: {left_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        f"Right Lane: {right_count}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 0, 0),
        2
    )

    cv2.putText(
        frame,
        signal,
        (20, 120),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 0, 255),
        2
    )

    cv2.imshow("Smart Traffic System", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
ser.close()