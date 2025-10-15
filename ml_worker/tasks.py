import os
import requests
import json
from datetime import datetime, timedelta
from celery import shared_task
from pystac_client import Client
import numpy as np
from shapely.geometry import shape

# --- Конфигурация ---
STAC_API_URL = "https://earth-search.aws.element84.com/v1"
CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
WORKER_TOKEN = os.getenv("WORKER_SECRET_TOKEN")

# --- Хелпер для отправки результата на бэкенд ---
def send_callback(analysis_id, status, result_data=None):
    """Отправляет результат анализа обратно на бэкенд."""
    if not CALLBACK_URL or not WORKER_TOKEN:
        print(f"[{analysis_id}] ERROR: CALLBACK_URL or WORKER_TOKEN not configured.")
        return

    payload = {
        "analysis_id": str(analysis_id),
        "status": status,
        "result_data": result_data or {}
    }
    headers = {
        "X-Worker-Token": WORKER_TOKEN,
        "Content-Type": "application/json"
    }
    try:
        response = requests.post(CALLBACK_URL, json=payload, headers=headers)
        response.raise_for_status()
        print(f"[{analysis_id}] Callback sent successfully with status {status}.")
    except requests.exceptions.RequestException as e:
        print(f"[{analysis_id}] ERROR: Failed to send callback: {e}")
        if e.response:
            print(f"[{analysis_id}] Response body: {e.response.text}")


def search_sentinel2_imagery(geometry: dict) -> str | None:
    """Ищет наиболее подходящий снимок Sentinel-2."""
    
    stac_client = Client.open(STAC_API_URL)
    
    # Определяем временной диапазон: последние 30 дней
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=30)
    date_range = f"{start_date.strftime('%Y-%m-%dT%H:%M:%SZ')}/{end_date.strftime('%Y-%m-%dT%H:%M:%SZ')}"

    search_params = {
        "collections": ["sentinel-2-l2a"],
        "intersects": geometry,
        "datetime": date_range,
        "query": {"eo:cloud_cover": {"lt": 20}}, # Облачность < 20%
        "sortby": [
            {"field": "properties.eo:cloud_cover", "direction": "asc"},
            {"field": "properties.datetime", "direction": "desc"}
        ],
        "limit": 1
    }
    
    search_result = stac_client.search(**search_params)
    
    items = list(search_result.items())
    if not items:
        return None
        
    # Возвращаем URL на Red и NIR каналы (B4 и B8)
    first_item = items[0]
    assets = {
        "red": first_item.assets["red"].href,
        "nir": first_item.assets["nir"].href,
        "thumbnail": first_item.assets["thumbnail"].href,
        "collected_date": first_item.properties["datetime"]
    }
    return assets


# --- Реализация задачи ---
@shared_task(name="run_fast_analysis_task", bind=True, max_retries=3)
def run_fast_analysis_task(self, analysis_id: str, field_id: int, geometry: dict):
    """
    Реальная логика быстрого анализа: поиск снимка, имитация расчета NDVI.
    """
    print(f"[{analysis_id}] Received fast analysis task for field {field_id}.")
    
    try:
        # Шаг 1: Поиск самого свежего снимка Sentinel-2
        print(f"[{analysis_id}] Searching for satellite imagery...")
        assets = search_sentinel2_imagery(geometry)

        if not assets:
            raise ValueError("No suitable satellite imagery found for the given geometry and date range.")

        print(f"[{analysis_id}] Found imagery collected on: {assets['collected_date']}")

        # Шаг 2: Имитация расчета NDVI
        # В реальной жизни здесь был бы код с rasterio для загрузки данных по URL
        # и расчета индекса.
        print(f"[{analysis_id}] Simulating NDVI calculation...")
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 3)

        # Формируем результат согласно брифу
        result = {
            "average_ndvi": avg_ndvi,
            "layer_url": f"/media/results/{analysis_id}/ndvi.tiff", # пока фейковый URL
            "image_thumbnail": assets.get("thumbnail"),
            "image_date": assets.get("collected_date")
        }
        
        # Шаг 3: Отправляем успешный результат на бэкенд
        send_callback(analysis_id, "SUCCESS", result)
        return f"Analysis {analysis_id} completed successfully with NDVI: {avg_ndvi}"

    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        # Повторяем задачу в случае ошибки (например, сетевой)
        raise self.retry(exc=e, countdown=60)