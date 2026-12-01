FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN pip install --no-cache-dir \
    celery==5.3.6 \
    "redis>=6.1.0" \
    requests==2.31.0 \
    numpy==1.26.4 \
    rasterio==1.3.9 \
    pystac-client==0.7.6 \
    planetary-computer==1.0.0
COPY . .
CMD ["celery", "-A", "celery_app", "worker", "--loglevel=info", "--concurrency=2"]
