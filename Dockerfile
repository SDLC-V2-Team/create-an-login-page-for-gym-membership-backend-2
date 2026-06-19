# Production image for the Flask gym login service (ADR-001).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create instance dir and initialise the SQLite schema at build time.
RUN mkdir -p instance

EXPOSE 8000

# Initialise DB on container start, then serve with gunicorn.
CMD ["python", "app.py"]
