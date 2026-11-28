FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

ENV PYTHONUNBUFFERED=1
CMD ["sh", "-c", "gunicorn --preload -w 2 -b 0.0.0.0:${APP_PORT:-3000} app:app"]
