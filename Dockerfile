FROM python:3.10-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc libc6-dev libpq-dev \
    && pip install --no-cache-dir -r requirements.txt \
    && rm -rf /var/lib/apt/lists/*
COPY *.py app-ads.txt AppleRootCA-G3.cer ./
COPY templates/ templates/
COPY src/ src/
COPY instance/ instance/
CMD ["gunicorn", "--threads", "10", "--timeout", "120", "--limit-request-field_size", "16384", "app:app"]
