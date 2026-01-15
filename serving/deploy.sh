source .env

# gcloud run deploy my-ml-api \
#   --source . \
#   --dockerfile serving/Dockerfile \
#   --region europe-west4 \
  # --set-env-vars \
  #   "GCS_BUCKET=$GCS_BUCKET,MODEL_NAME=$MODEL_NAME,MODEL_BASE_PATH=$MODEL_BASE_PATH,LOCAL_MODEL_PATH=/tmp/model.joblib"


# Create artifact registry
gcloud auth configure-docker $LOCATION-docker.pkg.dev
gcloud artifacts repositories create $REPOSITORY --repository-format docker --location $LOCATION --description "Demo Model Pipeline"


# Build docker imgae
docker build --platform linux/amd64 -t $IMAGE_NAME:$IMAGE_TAG -f ./serving/Dockerfile .



# Tag docker ui image
docker tag $IMAGE_NAME:$IMAGE_TAG $LOCATION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$IMAGE_TAG


# Push docker ui image to artifact
docker push $LOCATION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$IMAGE_TAG


# Deploy to cloud run
gcloud run deploy $IMAGE_NAME \
 --image $LOCATION-docker.pkg.dev/$PROJECT_ID/$REPOSITORY/$IMAGE_NAME:$IMAGE_TAG \
 --region $LOCATION \
 --platform managed \
 --allow-unauthenticated \
 --port=8080 \
 --cpu=1 \
 --memory=2Gi \
 --max-instances=10 \
 --service-account $SERVICE_ACCOUNT \
 --set-env-vars \
    "GCS_BUCKET=$GCS_BUCKET,MODEL_NAME=$MODEL_NAME,MODEL_BASE_PATH=$MODEL_BASE_PATH,LOCAL_MODEL_PATH=/tmp/model.joblib"
