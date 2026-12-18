import pandas as pd
import numpy as np
import json
from sklearn.ensemble import RandomForestRegressor
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

# 1. Load the data
df = pd.read_csv("plant_health_data.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(["Plant_ID", "Timestamp"]).reset_index(drop=True)

# 2. Build the deficit label: moisture lost by the next reading for the same plant
df["moisture_next"] = df.groupby("Plant_ID")["Soil_Moisture"].shift(-1)
df["deficit"] = df["Soil_Moisture"] - df["moisture_next"]
df = df.dropna(subset=["deficit"])

# 3. Features that match the Pi's hardware
feature_cols = ["Soil_Moisture", "Ambient_Temperature", "Humidity", "Light_Intensity"]
target_col = "deficit"

# 4. Chronological split (no shuffling, time series)
cutoff = df["Timestamp"].quantile(0.7)
train = df[df["Timestamp"] <= cutoff]
test = df[df["Timestamp"] > cutoff]

X_train = train[feature_cols].values.astype(np.float32)
y_train = train[target_col].values.astype(np.float32)
X_test = test[feature_cols].values.astype(np.float32)
y_test = test[target_col].values.astype(np.float32)

print("Train rows:", len(X_train), "| Test rows:", len(X_test))

# 5. Train the Random Forest
rf = RandomForestRegressor(n_estimators=50, max_depth=8, random_state=42)
rf.fit(X_train, y_train)

print("Train R²:", rf.score(X_train, y_train))
print("Test R²:", rf.score(X_test, y_test))

# 6. Export to ONNX (opset 21 for compatibility with older onnxruntime)
initial_type = [("float_input", FloatTensorType([None, len(feature_cols)]))]
onnx_model = convert_sklearn(rf, initial_types=initial_type, target_opset=21)
with open("cropsense_rf.onnx", "wb") as f:
    f.write(onnx_model.SerializeToString())

# 7. Save the feature order for inference.py
with open("feature_order.json", "w") as f:
    json.dump(feature_cols, f)

print("Saved cropsense_rf.onnx and feature_order.json")
print("Feature order:", feature_cols)