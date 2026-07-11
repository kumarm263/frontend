import numpy as np
import tensorflow as tf
from PIL import Image
import os
import io
import predict # Import module to access globals

def analyze_confidence():
    print("Loading model...")
    predict.load_model_and_classes()
    
    test_files = [
        ("Crop (test_leaf.jpg)", "test_leaf.jpg"),
        ("Non-Crop (Dummy Red)", None),
        ("Non-Crop (Dummy Noise)", None)
    ]

    for name, path in test_files:
        print(f"\n--- Analyzing {name} ---")
        
        if path and os.path.exists(path):
            with open(path, "rb") as f:
                img = Image.open(f).convert("RGB")
        elif path is None:
            if "Red" in name:
                img = Image.new('RGB', (224, 224), (255, 0, 0))
            else:
                img = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
        else:
            print("File not found.")
            continue
            
        # Get raw predictions
        arr = predict.preprocess(img)
        preds = predict._model.predict(arr)[0]
        
        # Determine Top 3
        top_indices = preds.argsort()[-3:][::-1]
        
        print(f"Top 3 Predictions:")
        for i in top_indices:
            print(f"  {predict._classes[i]}: {preds[i]:.4f}")
            
        print(f"Max Confidence: {np.max(preds):.4f}")

if __name__ == "__main__":
    analyze_confidence()
