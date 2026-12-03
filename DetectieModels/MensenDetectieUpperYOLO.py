# Mensen detecteren in (lucht)beelden met YOLO26 en OpenCV. Werkt op afbeelding, video en drone.
import cv2
from ultralytics import YOLO
from _bron import HERE, DEVICE, HALF, open_bron

OUTPUT_PATH = "images&videos/detection_result.jpg"
CONFIDENCE = 0.25
IMAGE_SIZE = 1280

model = YOLO(str(HERE / "yolo26m.pt"))
cap, is_img = open_bron("images&videos/drone_image_1.jpg")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    res = model.predict(frame, classes=[0], conf=CONFIDENCE, imgsz=IMAGE_SIZE,  # klasse 0 = person
                        device=DEVICE, half=HALF, verbose=False)[0]
    for b in res.boxes:
        x1, y1, x2, y2 = map(int, b.xyxy[0])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"Person {float(b.conf[0]):.2f}", (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    cv2.putText(frame, f"Personen: {len(res.boxes)}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

    cv2.imshow("YOLO26 - Person Detection", frame)
    if is_img:
        cv2.imwrite(OUTPUT_PATH, frame)
        print(f"{len(res.boxes)} personen, opgeslagen in {OUTPUT_PATH}")
        cv2.waitKey(0)
    elif cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()