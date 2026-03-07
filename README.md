# demo-model-pipeline

This repository is a demo machine learning pipeline for building, training, and serving a predictive model.

## Overview
The project demonstrates an end-to-end ML workflow using Python, with components for training a model, serving predictions via an API, and deploying to the cloud. It uses the Titanic dataset to predict passenger survival based on features like age, fare, class, gender, etc.

## Key Components

### Project Configuration (`pyproject.toml`)
- Python project managed with Poetry
- Dependencies include scikit-learn for ML, FastAPI/Uvicorn for the API, Google Cloud Storage for model storage, pandas for data handling, and joblib for model serialization
- Uses Ruff for linting

### Training (`training/train.py`)
- Trains a RandomForestClassifier on Titanic data
- Includes data preprocessing (imputation, one-hot encoding) via scikit-learn pipelines
- Splits data for validation and reports accuracy
- Saves trained models to Google Cloud Storage with versioning
- Maintains a "latest.txt" file to track the most recent model version

### API Serving (`app/main.py`)
- FastAPI application that loads the latest model version from GCS on startup
- Exposes a `/predict` endpoint that accepts feature dictionaries and returns survival predictions
- Designed for deployment in containers/cloud environments

### Scripts
- `run_train.sh`: Shell script that runs the training pipeline with environment variables from a `.env` file, generating timestamped model versions
- `run_api_call.bash`: Example curl command to test the prediction API with sample Titanic passenger data

### Deployment (`serving/`)
- `Dockerfile`: Multi-stage build that installs dependencies and runs the FastAPI app on port 8080
- `deploy.sh`: Automates building/pushing Docker images to Google Cloud Artifact Registry and deploying to Cloud Run with environment variables

## Workflow
1. Train a model locally or in CI/CD using `run_train.sh`
2. Models are versioned and stored in GCS
3. Deploy the API container to Cloud Run via `deploy.sh`
4. Serve predictions via the `/predict` endpoint

The setup emphasizes cloud-native ML practices with versioning, containerization, and serverless deployment.