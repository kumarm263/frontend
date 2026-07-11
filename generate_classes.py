import json
import os

DATASET_DIR = "dataset"
OUT_FILE = "model/classes.json"

classes = sorted(os.listdir(DATASET_DIR))
classes = [c for c in classes if os.path.isdir(os.path.join(DATASET_DIR, c))]

index_to_label = {str(i): cls for i, cls in enumerate(classes)}

os.makedirs("model", exist_ok=True)

with open(OUT_FILE, "w") as f:
    json.dump(index_to_label, f, indent=2)

print("classes.json created successfully!")
print(index_to_label)
