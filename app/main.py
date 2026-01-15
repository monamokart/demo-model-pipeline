import os

import joblib
import pandas as pd
from fastapi import FastAPI
from google.cloud import storage

app = FastAPI()

# Environment variables (with defaults)
GCS_BUCKET = os.environ["GCS_BUCKET"]
MODEL_NAME = os.environ["MODEL_NAME"]
MODEL_BASE_PATH = os.environ.get("MODEL_BASE_PATH", "models")
LOCAL_MODEL_PATH = os.environ.get("LOCAL_MODEL_PATH", "/tmp/model.joblib")


def load_model():
    client = storage.Client()
    bucket = client.bucket(GCS_BUCKET)

    latest_blob = bucket.blob(f"{MODEL_BASE_PATH}/{MODEL_NAME}/latest.txt")
    version = latest_blob.download_as_text().strip()

    model_blob = bucket.blob(f"{MODEL_BASE_PATH}/{MODEL_NAME}/{version}/model.joblib")
    model_blob.download_to_filename(LOCAL_MODEL_PATH)

    print(f"✅ Loaded model {MODEL_NAME}:{version}")
    return joblib.load(LOCAL_MODEL_PATH)


model = load_model()


@app.post("/predict")
def predict(features: dict):
    X = pd.DataFrame([features])
    pred = model.predict(X)
    return {"prediction": int(pred[0])}
