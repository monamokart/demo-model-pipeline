#!/usr/bin/env bash
set -euo pipefail

# Load .env
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
else
  echo "❌ .env file not found"
  exit 1
fi

# Timestamp version (UTC)
VERSION="v$(date -u +%Y%m%d_%H%M%S)"

# GCS paths
TRAIN_PATH="gs://${GCS_BUCKET}/data/${DATASET_NAME}"
MODEL_DIR="gs://${GCS_BUCKET}/models/${MODEL_NAME}"

echo "🚀 Starting training"
echo "• Train path : ${TRAIN_PATH}"
echo "• Model dir  : ${MODEL_DIR}"
echo "• Version    : ${VERSION}"

python training/train.py \
  --train_path "${TRAIN_PATH}" \
  --model_dir "${MODEL_DIR}" \
  --version "${VERSION}"

echo "✅ Training finished"