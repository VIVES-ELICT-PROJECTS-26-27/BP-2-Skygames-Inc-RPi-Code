import sys
import cv2
from ultralytics import YOLO
from _bron import HERE, DEVICE, HALF, open_bron

# Gebruik: python AutoDetectieUpperYOLO.py [model.pt]
model = YOLO(str(HERE / (sys.argv[1] if len(sys.argv) > 1 else 'yolov8n.pt')))
cap, is_img = open_bron('images&videos/cars_test2.mp4')

# werkt voor COCO-modellen en VisDrone-modellen (zelfde klassenamen)
VOERTUIGEN = {'car', 'van', 'truck', 'bus'}
ids = [i for i, naam in model.names.items() if naam in VOERTUIGEN]

while True:
    ret, frame = cap.read()
    if not ret:  # ret = frame gelezen of niet
        break

    res = model.predict(frame, classes=ids, conf=0.3, imgsz=1024, device=DEVICE, half=HALF, verbose=False)[0]
    for b in res.boxes:
        x1, y1, x2, y2 = map(int, b.xyxy[0])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{model.names[int(b.cls[0])]} {b.conf[0]:.2f}", (x1, y1 - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.imshow('video', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):  # stoppen met 'q'
        break

if is_img:
    cv2.waitKey(0)
cap.release()
cv2.destroyAllWindows()