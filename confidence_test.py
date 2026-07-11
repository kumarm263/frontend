import unittest
from unittest.mock import patch
from predict import predict_image_bytes
import io
from PIL import Image

class TestConfidence(unittest.TestCase):
    @patch('predict.load_model_and_classes')
    @patch('predict._model')
    @patch('predict._classes', ['class0', 'class1', 'class2'])
    @patch('predict.is_crop') # Mock is_crop to pass
    @patch('predict.preprocess')
    def test_confidence_threshold(self, mock_preprocess, mock_iscrop, mock_model, mock_load):
        # Setup mocks
        mock_iscrop.return_value = True
        mock_preprocess.return_value = 'dummy_arr'
        
        # Test Case 1: High Confidence (Should Pass)
        # Prediction: [0.1, 0.8, 0.1] -> Max 0.8 -> Pass
        mock_model.predict.return_value = [[0.1, 0.8, 0.1]]
        
        img_bytes = io.BytesIO()
        Image.new('RGB', (100, 100)).save(img_bytes, format='JPEG')
        img_bytes = img_bytes.getvalue()
        
        label, conf = predict_image_bytes(img_bytes)
        print(f"High Conf Test: Label={label}, Conf={conf}")
        self.assertGreaterEqual(conf, 0.70)

        # Test Case 2: Low Confidence (Should Fail)
        # Prediction: [0.4, 0.3, 0.3] -> Max 0.4 -> Fail
        mock_model.predict.return_value = [[0.4, 0.3, 0.3]]
        
        try:
            predict_image_bytes(img_bytes)
            print("FAIL: Low confidence should check failed to raise ValueError")
        except ValueError as e:
            print(f"PASS: Low confidence rejected: {e}")

if __name__ == '__main__':
    unittest.main()
