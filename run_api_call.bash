# curl -X POST http://127.0.0.1:8000/predict \
curl -X POST https://inference-api-154396794347.europe-west4.run.app/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Age": 26,
    "Fare": 10,
    "SibSp": 0,
    "Pclass": 3,
    "Sex": "female",
    "Embarked": "S",
    "Parch": 0
  }'
