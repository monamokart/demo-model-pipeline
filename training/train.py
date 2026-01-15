import argparse
import os

import joblib
import pandas as pd
from google.cloud import storage
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--train_path", required=True, help="GCS path to train.csv")
    parser.add_argument("--model_dir", required=True, help="GCS base model directory")
    parser.add_argument("--version", required=True, help="Model version (e.g. v1)")
    return parser.parse_args()


def load_data(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def build_pipeline():
    numeric_features = ["Age", "Fare", "SibSp", "Parch"]
    categorical_features = ["Pclass", "Sex", "Embarked"]

    numeric_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
        ]
    )

    categorical_transformer = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore")),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ]
    )

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        random_state=42,
    )

    return Pipeline(
        steps=[
            ("preprocessing", preprocessor),
            ("model", model),
        ]
    )


def upload_to_gcs(local_path: str, gcs_path: str):
    client = storage.Client()
    bucket_name, *blob_parts = gcs_path.replace("gs://", "").split("/")
    bucket = client.bucket(bucket_name)
    blob = bucket.blob("/".join(blob_parts))
    blob.upload_from_filename(local_path)


def main():
    args = parse_args()

    print("📥 Loading data...")
    df = load_data(args.train_path)

    X = df.drop(columns=["Survived"])
    y = df["Survived"]

    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)

    print("🧠 Training model...")
    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    val_preds = pipeline.predict(X_val)
    acc = accuracy_score(y_val, val_preds)
    print(f"✅ Validation accuracy: {acc:.4f}")

    # Save locally
    os.makedirs("/tmp/model", exist_ok=True)
    local_model_path = "/tmp/model/model.joblib"
    joblib.dump(pipeline, local_model_path)

    # Upload model
    model_gcs_path = f"{args.model_dir}/{args.version}/model.joblib"
    upload_to_gcs(local_model_path, model_gcs_path)

    # Update latest.txt
    latest_path = f"{args.model_dir}/latest.txt"
    upload_to_gcs(
        local_path=write_tmp_latest(args.version),
        gcs_path=latest_path,
    )

    print(f"🚀 Model uploaded to {model_gcs_path}")


def write_tmp_latest(version: str) -> str:
    path = "/tmp/model/latest.txt"
    with open(path, "w") as f:
        f.write(version)
    return path


if __name__ == "__main__":
    main()
