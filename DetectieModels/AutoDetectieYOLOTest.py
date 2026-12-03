import os
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
import sys
import cv2
from huggingface_hub import hf_hub_download
from ultralytics import YOLO

#Gebruik: python autos_yolo_visdrone.py [video.mp4]
#Het model (YOLOv8n getraind op drone/bovenaanzicht) wordt de eerste keer automatisch gedownload.
video = sys.argv[1] if len(sys.argv) > 1 else 'cars_test4.mp4'
model = YOLO(hf_hub_download('mshamrai/yolov8n-visdrone', 'best.pt'))

VOERTUIGEN = {'car', 'van', 'truck', 'bus'}
ids = [i for i, naam in model.names.items() if naam in VOERTUIGEN]

STAP = 3  # verwerk elk 3e frame (lichter voor de Raspberry Pi)

cap = cv2.VideoCapture(video)
i, boxen = 0, []
while True:
    ret, frame = cap.read()
    if not ret:
        break

    if i % STAP == 0:
        res = model.predict(frame, classes=ids, conf=0.3, imgsz=640, verbose=False)[0]
        boxen = [(*map(int, b.xyxy[0]), model.names[int(b.cls[0])], float(b.conf[0])) for b in res.boxes]
    i += 1

    for x1, y1, x2, y2, naam, conf in boxen:
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{naam} {conf:.2f}", (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow('video', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()