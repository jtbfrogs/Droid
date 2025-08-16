import cv2
import serial
import time

# === CONFIG ===
ESP_PORT = "COM5"      # <-- Update for your setup!
BAUD_RATE = 115200
FRAME_WIDTH = 640

LEFT_ZONE = FRAME_WIDTH * 0.33
RIGHT_ZONE = FRAME_WIDTH * 0.66

TOO_CLOSE = 150
TOO_FAR = 90

# Load classifiers
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
body_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_fullbody.xml')

# Connect to ESP32
ser = serial.Serial(ESP_PORT, BAUD_RATE)
time.sleep(2)
print("[✓] Connected to ESP32")

# Start camera
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)

current_command = "STOP"

def send_command(cmd):
    global current_command
    if cmd != current_command:
        ser.write((cmd + '\n').encode())
        print("Sent:", cmd)
        current_command = cmd

while True:
    ret, frame = cap.read()
    if not ret:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    bodies = body_cascade.detectMultiScale(gray, 1.1, 3)

    targets = []

    for (x, y, w, h) in faces:
        targets.append(('face', x, y, w, h))

    for (x, y, w, h) in bodies:
        targets.append(('body', x, y, w, h))

    # Pick the largest target (face or body)
    if targets:
        largest = max(targets, key=lambda t: t[3] * t[4])  # w * h
        label, x, y, w, h = largest
        cx = x + w // 2

        # Draw box and label
        color = (0, 255, 0) if label == 'face' else (255, 0, 0)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame, f"{label.upper()} {w}px", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Steer based on center X
        if cx < LEFT_ZONE:
            command = "LEFT"
        elif cx > RIGHT_ZONE:
            command = "RIGHT"
        else:
            # Forward/backward by size
            if w < TOO_FAR:
                command = "FORWARD"
            elif w > TOO_CLOSE:
                command = "BACKWARD"
            else:
                command = "STOP"
    else:
        command = "STOP"

    send_command(command)

    # Draw steering zones
    cv2.line(frame, (int(LEFT_ZONE), 0), (int(LEFT_ZONE), frame.shape[0]), (150, 150, 150), 1)
    cv2.line(frame, (int(RIGHT_ZONE), 0), (int(RIGHT_ZONE), frame.shape[0]), (150, 150, 150), 1)
    cv2.putText(frame, f"Command: {current_command}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 255, 200), 2)
    cv2.imshow("Droid Vision: Face + Body", frame)

    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
ser.close()
cv2.destroyAllWindows()
