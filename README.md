# RootWatch: An Edge-AI System for Precision Plant Watering

An edge-AI plant watering system. A Raspberry Pi 4 collects soil moisture,
temperature, humidity, and light data, runs a Random Forest regressor
exported to ONNX, and actuates a relay-controlled pump.

## Repository contents

- `train.py` — trains the Random Forest on `plant_health_data.csv`, exports
  `cropsense_rf.onnx` and `feature_order.json`
- `baseline.py` — fixed-timer baseline on the same test split
- `inference.py` — ONNX Runtime inference on the Pi
- `sensor_reader.py` — reads all sensors and runs the live loop
- `actuator.py` — relay control and pump timing
- `feature_order.json` — feature order used by inference
- `test_soil.py`, `test_dht.py` — sensor bring-up scripts
- ## Reproducing the headline result

Dataset: `plant_health_data.csv` (Kaggle: https://www.kaggle.com/code/sulaniishara/plant-health-prediction-with-ml/input)

Train (needs pandas, scikit-learn, skl2onnx):
    python3 train.py
Expected output:
    Train rows: 833 | Test rows: 357
    Train R²: 0.80 | Test R²: 0.41

Baseline comparison:
    python3 baseline.py
Expected output:
    Baseline MAE: 9.82 | Model MAE: 7.83 | Improvement: 20.3%

Inference on the Pi (with cropsense_rf.onnx and feature_order.json):
    python3 -c "from inference import predict_deficit; print(predict_deficit({'Soil_Moisture':25.0,'Ambient_Temperature':23.0,'Humidity':55.0,'Light_Intensity':500.0}))"
Expected output: a single float (predicted moisture deficit)

