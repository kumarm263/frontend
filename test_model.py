# test_model.py
from predict import predict_image_bytes, load_model_and_classes
from PIL import Image

TEST_IMAGE = "test_leaf.jpg"   # put a JPG/PNG test image in backend/ and name it this

if __name__ == "__main__":
    print("Loading model and classes...")
    load_model_and_classes()
    print("Model & classes loaded.")
    print("Loading test image:", TEST_IMAGE)
    with open(TEST_IMAGE, "rb") as f:
        b = f.read()
    label, conf = predict_image_bytes(b)
    print("Predicted:", label, f"({conf*100:.2f}%)")
