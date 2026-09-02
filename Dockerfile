# Shared Python image for the studio backend and CLI benchmarks - the same
# image, just started with a different command per docker-compose.yml
# service. Every provider adapter still makes real API calls from inside
# the container exactly as it does on bare metal - Docker changes nothing
# about this repo's "no faked results" rule (see docs/METHODOLOGY.md).

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8420

CMD ["python", "studio/backend/main.py"]
