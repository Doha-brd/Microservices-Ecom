# Stage 1: Build dependencies
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Install curl for healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# Copy from builder
COPY --from=builder /app/deps /usr/local/lib/python3.11/site-packages
COPY main.py .

ENV PORT=3002
EXPOSE 3002

CMD ["python", "main.py"]
