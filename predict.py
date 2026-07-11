# predict.py
import json
import numpy as np
from PIL import Image
import tensorflow as tf
import io
import os
import re

MODEL_PATH = "model/plant_disease_mobilenetv2.h5"
CLASSES_JSON = "model/classes.json"
IMG_SIZE = (224, 224)

_model = None
_classes = None
_validator_model = None

def load_model_and_classes():
    global _model, _classes, _validator_model
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found at {MODEL_PATH}. Please run train.py")
        _model = tf.keras.models.load_model(MODEL_PATH)
    if _classes is None:
        if not os.path.exists(CLASSES_JSON):
            raise FileNotFoundError(f"Classes file not found at {CLASSES_JSON}. Run train.py first.")
        with open(CLASSES_JSON, "r") as f:
            data = json.load(f)
        # create list ordered by numeric index 0..N-1
        _classes = [data[str(i)] for i in range(len(data))]
    
    # Load validator model (MobileNetV2)
    if _validator_model is None:
        # Include top=True to get standard ImageNet classes
        _validator_model = tf.keras.applications.MobileNetV2(weights="imagenet")


def is_crop(img: Image.Image) -> bool:
    """
    Returns True if the image is likely a crop/plant/fruit/veg, OR if it's NOT a clearly blocked object.
    Uses MobileNetV2 pre-trained on ImageNet.
    """
    # 1. Resize/Preprocess for MobileNetV2
    img_resized = img.convert("RGB").resize((224, 224))
    arr = np.array(img_resized, dtype=np.float32)
    arr = np.expand_dims(arr, axis=0)
    arr = tf.keras.applications.mobilenet_v2.preprocess_input(arr)

    # 2. Predict
    load_model_and_classes() # ensure _validator_model is loaded
    preds = _validator_model.predict(arr)
    
    # 3. Decode predictions
    decoded = tf.keras.applications.mobilenet_v2.decode_predictions(preds, top=3)[0]
    
    # 4. Check BLOCKLIST keywords
    # If any of these are found, we REJECT.
    # Otherwise, we ACCEPT (Permissive Mode).
    blocklist_keywords = [
        "person", "man", "woman", "human", "face", "girl", "boy", 
        "vehicle", "car", "bus", "truck", "bicycle", "bike", "motorcycle", "train", "airplane", "boat",
        "book", "paper", "computer", "laptop", "phone", "screen", "monitor",
        "building", "house", "shop", "street", "road", "highway"
    ]
    
    print("Validator predictions:", [(d[1], float(d[2])) for d in decoded])
    top_labels = [d[1] for d in decoded]
    
    for _, label, _ in decoded:
        label_lower = label.lower()
        # Use regex to match whole words only (e.g. match 'car' but NOT 'cardoon' or 'carpet')
        if any(re.search(rf"\b{kw}\b", label_lower) for kw in blocklist_keywords):
             detected_str = ", ".join(top_labels)
             raise ValueError(f"The uploaded image appears to be a non-crop object. Detected: [{detected_str}]. Please upload an image of a plant leaf.")
            
    # If no blocklist keywords found, ACCEPT everything else (including 'snake' for corn, 'strawberry', etc.)
    return True

def preprocess(img: Image.Image):
    img = img.convert("RGB").resize(IMG_SIZE)
    arr = np.array(img) / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr

def predict_image_bytes(image_bytes: bytes):
    load_model_and_classes()
    img = Image.open(io.BytesIO(image_bytes))
    
    # Validate if it's a crop (will raise ValueError if rejected)
    is_crop(img)
    
    arr = preprocess(img)
    preds = _model.predict(arr)[0]
    idx = int(np.argmax(preds))
    label = _classes[idx]
    confidence = float(preds[idx])
    
    # 5. Confidence Threshold Check (Robustness Layer)
    # If the model is not at least 70% sure, it's likely a random non-crop object 
    # that bypassed the blocklist (e.g. a blurred shape or unknown texture).
    if confidence < 0.70:
        raise ValueError(f"The image is unclear or doesn't look like a supported crop (Confidence: {confidence*100:.1f}%). Please upload a clear photo of a plant leaf.")

    return label, confidence

