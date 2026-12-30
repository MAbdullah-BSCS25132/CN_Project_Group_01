FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

RUN useradd --create-home appuser \
 && mkdir -p /app/uploads \
 && chown -R appuser /app/uploads
USER appuser

EXPOSE 8000
CMD ["sh", "-c", "exec gunicorn app.main:app -k uvicorn_worker.UvicornWorker -w 2 -b 0.0.0.0:8000 --forwarded-allow-ips=${FORWARDED_ALLOW_IPS} --access-logfile - --timeout 300"]
