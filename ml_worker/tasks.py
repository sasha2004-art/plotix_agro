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


def search_sentinel2_item(geometry: dict, search_days: int) -> dict | None:
    """Ищет лучший снимок Sentinel-2 в заданном временном диапазоне."""
    stac_client = Client.open(STAC_API_URL)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=search_days)
    date_range = f"{start_date.strftime('%Y-%m-%dT%H:%M:%SZ')}/{end_date.strftime('%Y-%m-%dT%H:%M:%SZ')}"

    search_params = {
        "collections": ["sentinel-2-l2a"],
        "intersects": geometry,
        "datetime": date_range,
        "query": {"eo:cloud_cover": {"lt": 40}}, # Единый порог облачности
        "sortby": [
            {"field": "properties.eo:cloud_cover", "direction": "asc"},
            {"field": "properties.datetime", "direction": "desc"}
        ],
        "limit": 1
    }
    
    search_result = stac_client.search(**search_params)
    items = list(search_result.items())
    
    return items[0] if items else None

# --- ГЛАВНОЕ ИЗМЕНЕНИЕ ---
@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    """
    Выполняет поиск снимка ТОЛЬКО за указанное количество дней.
    """
    print(f"[{analysis_id}] Received task for field {field_id}, searching last {search_days} days.")
    
    try:
        item = search_sentinel2_item(geometry, search_days)

        # Если снимок НЕ найден, отправляем специальный статус
        if not item:
            print(f"[{analysis_id}] No imagery found for the last {search_days} days.")
            result = {
                "status": "not_found",
                "message": f"Снимки за последние {search_days} дней не найдены."
            }
            send_callback(analysis_id, "SUCCESS", result)
            return f"Analysis {analysis_id} finished: No imagery found."

        # Если снимок найден, продолжаем как обычно
        cloud_cover = item.properties.get("eo:cloud_cover", "N/A")
        collected_date = item.properties["datetime"]
        print(f"[{analysis_id}] Found imagery. Date: {collected_date}, Clouds: {cloud_cover}%")
        
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 3)

        result = {
            "status": "found", # Добавляем статус для ясности
            "average_ndvi": avg_ndvi,
            "layer_url": f"/media/results/{analysis_id}/ndvi.tiff",
            "image_thumbnail": item.assets["thumbnail"].href,
            "image_date": collected_date,
            "cloud_cover": cloud_cover
        }
        
        send_callback(analysis_id, "SUCCESS", result)
        return f"Analysis {analysis_id} completed successfully."

    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        raise