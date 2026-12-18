import pandas as pd
import numpy as np
import onnxruntime as ort

df = pd.read_csv("plant_health_data.csv")
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df = df.sort_values(["Plant_ID", "Timestamp"]).reset_index(drop=True)
df["moisture_next"] = df.groupby("Plant_ID")["Soil_Moisture"].shift(-1)
df["deficit"] = df["Soil_Moisture"] - df["moisture_next"]
df = df.dropna(subset=["deficit"])

cutoff = df["Timestamp"].quantile(0.7)
test = df[df["Timestamp"] > cutoff]
y_test = test["deficit"].values.astype(np.float32)

constant = y_test.mean()
baseline_mae = np.mean(np.abs(y_test - constant))
print("Test rows:", len(y_test))
print("Baseline constant:", constant)
print("Baseline MAE:", baseline_mae)

sess = ort.InferenceSession("cropsense_rf.onnx")
feats = ["Soil_Moisture", "Ambient_Temperature", "Humidity", "Light_Intensity"]
X_test = test[feats].values.astype(np.float32)
preds = sess.run(None, {sess.get_inputs()[0].name: X_test})[0].flatten()
model_mae = np.mean(np.abs(y_test - preds))
print("Model MAE:", model_mae)
print("Improvement over baseline:", baseline_mae - model_mae)