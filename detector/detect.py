from ultralytics import YOLO

# Load YOLO model
model = YOLO("yolov8n.pt")

def detect_objects(image_path):

    results = model(image_path)

    detected_objects = []

    for r in results:

        for box in r.boxes:

            cls_id = int(box.cls[0])
            label = model.names[cls_id]
            confidence = float(box.conf[0]) * 100

            detected_objects.append({
                "name": label,
                "confidence": f"{confidence:.2f}%"
            })

        output_filename = "output_" + image_path.split("\\")[-1]
        output_path = "media/" + output_filename

        r.save(filename=output_path)

    return output_filename, detected_objects