import subprocess
import cv2
import numpy as np

INPUT_VIDEO = "public/input_reel.mp4"
TEMP_NO_AUDIO = "public/input_reel_clean_noaudio.mp4"
FINAL_CLEAN = "public/input_reel_clean.mp4"

cap = cv2.VideoCapture(INPUT_VIDEO)
fps = cap.get(cv2.CAP_PROP_FPS)
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

out = cv2.VideoWriter(TEMP_NO_AUDIO, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

# Target the middle caption band (48% to 78% height, 8% to 92% width)
y1, y2 = int(h * 0.48), int(h * 0.78)
x1, x2 = int(w * 0.08), int(w * 0.92)
dilate_kernel = np.ones((25, 25), np.uint8)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    roi = frame[y1:y2, x1:x2]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)

    # Detect pure bright white caption fill (low saturation, very high brightness)
    white_mask = cv2.inRange(hsv, (0, 0, 225), (180, 45, 255))

    # Filter out large background blocks (like white website pages) by keeping letter-sized contours
    contours, _ = cv2.findContours(white_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    letter_mask = np.zeros_like(white_mask)
    for cnt in contours:
        bx, by, bw, bh = cv2.boundingRect(cnt)
        if 8 <= bw <= int(w * 0.35) and 14 <= bh <= int(h * 0.12):
            cv2.drawContours(letter_mask, [cnt], -1, 255, -1)

    # Expand mask to swallow the thick black stroke around each white letter
    expanded_roi_mask = cv2.dilate(letter_mask, dilate_kernel, iterations=1)

    full_mask = np.zeros((h, w), dtype=np.uint8)
    full_mask[y1:y2, x1:x2] = expanded_roi_mask

    cleaned = cv2.inpaint(frame, full_mask, 5, cv2.INPAINT_TELEA)
    out.write(cleaned)

cap.release()
out.release()

# Mux original client audio back into the cleaned video
subprocess.run(
    [
        "ffmpeg", "-y",
        "-i", TEMP_NO_AUDIO,
        "-i", INPUT_VIDEO,
        "-c:v", "libx264", "-crf", "20", "-preset", "fast",
        "-map", "0:v:0", "-map", "1:a:0",
        FINAL_CLEAN,
    ],
    check=True,
)
print("Done! Clean video ready at:", FINAL_CLEAN)