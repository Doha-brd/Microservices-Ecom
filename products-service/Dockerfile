# Stage 1: Build dependencies
FROM python:3.11-slim AS builder

WORKDIR /app
COPY requirements.txt .
# Install dependencies into a separate folder for multi-stage copy
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt

# Stage 2: Runtime
FROM python:3.11-slim

WORKDIR /app

# Install curl for healthchecks as requested
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*

# Copy dependencies and source from builder
COPY --from=builder /app/deps /usr/local/lib/python3.11/site-packages
COPY main.py .

ENV PORT=3001
EXPOSE 3001

# Command to run the application
CMD ["python", "main.py"]
