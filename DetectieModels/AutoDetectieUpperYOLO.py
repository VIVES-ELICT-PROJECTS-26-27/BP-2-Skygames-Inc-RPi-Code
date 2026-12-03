import os
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
import sys
import cv2
from ultralytics import YOLO

# Gebruik: python autos_yolo_bovenaanzicht.py [model.pt] [video.mp4]
model = YOLO(sys.argv[1] if len(sys.argv) > 1 else 'yolov8n.pt')
cap = cv2.VideoCapture(sys.argv[2] if len(sys.argv) > 2 else 'cars_test2.mp4')

# werkt voor COCO-modellen en VisDrone-modellen (zelfde klassenamen)
VOERTUIGEN = {'car', 'van', 'truck', 'bus'}
ids = [i for i, naam in model.names.items() if naam in VOERTUIGEN]

# CV2 Contouren tekenen
while True:
    # Lees een frame van de video
    ret, frame = cap.read() 
    if not ret: # (ret betekend return value true/false = frame of geen frame meer)
        break

    # Voer de detectie uit op het frame
    for b in model.predict(frame, classes=ids, conf=0.3, imgsz=1024, verbose=False)[0].boxes:
        x1, y1, x2, y2 = map(int, b.xyxy[0]) # coördinaten van de bounding box
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2) # teken de bounding box
        cv2.putText(frame, f"{model.names[int(b.cls[0])]} {b.conf[0]:.2f}", (x1, y1 - 8), # Tekst van de klasse voertuig en hoe zeker hij is van de detectie
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2) # gwn font, grootte, kleur en dikte van de tekst

    # Toon het frame met de gedetecteerde voertuigen
    cv2.imshow('video', frame)
    if cv2.waitKey(25) & 0xFF == ord('q'): # stoppen met 'q'
        break

cap.release()
cv2.destroyAllWindows()