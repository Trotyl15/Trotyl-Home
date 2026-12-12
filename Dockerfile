FROM python:3.10-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev libpq-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && rm -rf /var/lib/apt/lists/*
COPY *.py app-ads.txt ./
COPY templates/ templates/
COPY src/ src/
COPY instance/ instance/
CMD ["gunicorn", "app:app"]
