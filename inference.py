import onnxruntime as ort
import numpy as np
import json

with open("feature_order.json") as f:
    FEATURE_ORDER = json.load(f)

session = ort.InferenceSession("cropsense_rf.onnx")
input_name = session.get_inputs()[0].name

def predict_deficit(features: dict):
    """
    features: dict mapping column name -> value.
    Keys must match FEATURE_ORDER; missing keys default to 0.0.
    Returns predicted moisture deficit (percentage points).
    """
    vector = [features.get(col, 0.0) for col in FEATURE_ORDER]
    x = np.array([vector], dtype=np.float32)
    result = session.run(None, {input_name: x})
    return float(np.asarray(result[0]).flatten()[0])