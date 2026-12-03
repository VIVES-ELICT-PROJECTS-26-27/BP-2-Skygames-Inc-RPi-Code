import os
DEVICE = os.getenv("DETECT_DEVICE", "cpu")
import supervision as sv
from rfdetr import RFDETRBase
from rfdetr.assets.coco_classes import COCO_CLASSES

# 1. Laad het model (gebruik RFDETRNano of RFDETRSmall voor hogere FPS)
model = RFDETRBase()
# Optioneel: model.optimize_for_inference() # Versnelt verwerking op GPU/CPU

# 2. Stel de annotators in om kaders en labels te tekenen
box_annotator = sv.BoxAnnotator()
label_annotator = sv.LabelAnnotator()

# 3. Definieer de functie die elk afzonderlijk videoframe verwerkt
def process_frame(frame, index):
    # Voer detectie uit op het huidige frame
    detections = model.predict(frame, threshold=0.5)
    
    # Maak labels met klassenaam en betrouwbaarheidsscore
    labels = [
        f"{COCO_CLASSES[class_id]} {confidence:.2f}"
        for class_id, confidence in zip(detections.class_id, detections.confidence)
    ]
    
    # Teken kaders en tekst op het frame
    annotated_frame = box_annotator.annotate(scene=frame.copy(), detections=detections)
    annotated_frame = label_annotator.annotate(scene=annotated_frame, detections=detections, labels=labels)
    
    return annotated_frame

# 4. Verwerk de volledige video automatisch
sv.process_video(
    source_path="cars_test3.mp4",
    target_path="uitvoer_video.mp4",
    callback=process_frame
)

print("Video succesvol verwerkt!")