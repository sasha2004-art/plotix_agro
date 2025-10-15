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


def find_best_sentinel2_item(geometry: dict) -> tuple[dict | None, bool]:
    """
    Ищет лучший снимок Sentinel-2.
    Сначала ищет за последние 7 дней. Если не находит, ищет самый свежий
    из доступных за все время.
    Возвращает (объект item, флаг is_recent).
    """
    stac_client = Client.open(STAC_API_URL)
    
    # --- Попытка 1: Ищем идеальный снимок за последнюю неделю ---
    recent_date = datetime.utcnow() - timedelta(days=7)
    date_range = f"{recent_date.strftime('%Y-%m-%dT%H:%M:%SZ')}/{datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}"
    
    search_params = {
        "collections": ["sentinel-2-l2a"],
        "intersects": geometry,
        "datetime": date_range,
        "query": {"eo:cloud_cover": {"lt": 25}}, # Для свежих снимков можно быть чуть строже
        "sortby": [
            {"field": "properties.eo:cloud_cover", "direction": "asc"},
            {"field": "properties.datetime", "direction": "desc"}
        ],
        "limit": 1
    }
    
    search_result = stac_client.search(**search_params)
    items = list(search_result.items())
    
    if items:
        print("Found a recent item from the last 7 days.")
        return items[0], True # Возвращаем item и флаг is_recent = True

    # --- Попытка 2: Если ничего не найдено, ищем лучший за все время ---
    print("No recent item found. Searching for the best available item of all time...")
    del search_params["datetime"] # Убираем ограничение по дате
    search_params["query"] = {"eo:cloud_cover": {"lt": 60}} # Ослабляем требования к облачности

    search_result = stac_client.search(**search_params)
    items = list(search_result.items())

    if items:
        print("Found the best available older item.")
        return items[0], False # Возвращаем item и флаг is_recent = False

    return None, False


@shared_task(name="run_fast_analysis_task", bind=True, max_retries=3)
def run_fast_analysis_task(self, analysis_id: str, field_id: int, geometry: dict):
    try:
        print(f"[{analysis_id}] Received fast analysis task for field {field_id}.")
        item, is_recent = find_best_sentinel2_item(geometry)

        if not item:
            raise ValueError("Не удалось найти подходящие спутниковые снимки для этого региона.")

        cloud_cover = item.properties.get("eo:cloud_cover", "N/A")
        collected_date = item.properties["datetime"]
        print(f"[{analysis_id}] Found imagery. Date: {collected_date}, Clouds: {cloud_cover}%, Recent: {is_recent}")
        
        print(f"[{analysis_id}] Simulating NDVI calculation...")
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 3)

        # Добавляем в результат новые данные для фронтенда
        result = {
            "average_ndvi": avg_ndvi,
            "layer_url": f"/media/results/{analysis_id}/ndvi.tiff",
            "image_thumbnail": item.assets["thumbnail"].href,
            "image_date": collected_date,
            "is_recent": is_recent,
            "cloud_cover": cloud_cover
        }
        
        send_callback(analysis_id, "SUCCESS", result)
        return f"Analysis {analysis_id} completed successfully."

    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        # Не будем повторять задачу, если снимки просто не найдены
        if isinstance(e, ValueError):
            return f"Task {analysis_id} failed permanently: {e}"
        raise self.retry(exc=e, countdown=60)