FROM python:3.11-slim

COPY ./pyproject.toml pyproject.toml
COPY ./poetry.lock poetry.lock
# Set the env variables into requirements
#RUN (perl -pe 's/\$([_A-Z]+)/$ENV{$1}/g' < pyproject.toml) > pyproject.toml.tmp && mv pyproject.toml.tmp pyproject.toml
# Set the working directory to /pip-packages
WORKDIR /pip-packages/
# Download the requirements with pip
RUN pip install --no-cache-dir --upgrade pip setuptools wheel
RUN pip install poetry
RUN poetry config virtualenvs.create false
RUN poetry install --no-interaction --no-ansi --no-root

# Set Workdir
WORKDIR /service
# Copy workdir content
COPY ./app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]