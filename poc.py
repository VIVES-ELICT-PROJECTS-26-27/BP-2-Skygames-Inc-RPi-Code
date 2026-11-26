# Voorbeeldcode voor het detecteren van mensen in een (lucht)beeld. Gebruik YOLO26 en OpenCV...

import cv2
from ultralytics import YOLO

# Packages installeren: pip install ultralytics opencv-python

# --------------------------------------------------
# Configuratie
# --------------------------------------------------
IMAGE_PATH = "images&videos/drone_image_1.jpg"
OUTPUT_PATH = "images&videos/detection_result.jpg"
MODEL_PATH = "yolo26m.pt"
CONFIDENCE = 0.25
IMAGE_SIZE = 1280

# --------------------------------------------------
# YOLO-model laden.
# --------------------------------------------------
print("Loading YOLO26 model...")
model = YOLO(MODEL_PATH)

# --------------------------------------------------
# Afbeelding inlezen.
# --------------------------------------------------
image = cv2.imread(IMAGE_PATH)
if image is None:
    raise FileNotFoundError(
        f"Cannot load image: {IMAGE_PATH}"
    )

print(f"Image size: {image.shape[1]} x {image.shape[0]}")

# --------------------------------------------------
# Personen detecteren.
# --------------------------------------------------
print("Detecting persons...")
results = model.predict(
    source=image,
    classes=[0],          # Class 0 = person
    conf=CONFIDENCE,
    imgsz=IMAGE_SIZE,
    verbose=False
)
print("detected persons")
# --------------------------------------------------
# Bounding boxes tekenen.
# --------------------------------------------------
person_count = 0
for result in results:
    boxes = result.boxes
    for box in boxes:
        # Bounding box coördinaten
        x1, y1, x2, y2 = map(
            int, box.xyxy[0].tolist()
        )

        # Confidence score
        confidence = float(box.conf[0])

        person_count += 1

        # Bounding box tekenen
        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

        # Label tekenen
        label = f"Person {confidence:.2f}"

        cv2.putText(
            image,
            label,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2
        )

# --------------------------------------------------
# Resultaat tonen en opslaan.
# --------------------------------------------------
print(f"Detected persons: {person_count}")
cv2.imwrite(OUTPUT_PATH, image)
cv2.imshow("YOLO26 - Person Detection", image)
cv2.waitKey(0)
cv2.destroyAllWindows()
print(f"Result saved to: {OUTPUT_PATH}")
