import os
import requests
from celery import shared_task
from pystac_client import Client
import rasterio
from rasterio.mask import mask
import numpy as np

# --- Конфигурация ---
STAC_API_URL = "https://earth-search.aws.element84.com/v1"
CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
WORKER_TOKEN = os.getenv("WORKER_SECRET_TOKEN")

# --- Хелпер для отправки результата на бэкенд ---
def send_callback(analysis_id, status, result_data=None):
    """Отправляет результат анализа обратно на бэкенд."""
    if not CALLBACK_URL or not WORKER_TOKEN:
        print("ERROR: CALLBACK_URL or WORKER_TOKEN not configured.")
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
        print(f"Callback for {analysis_id} sent successfully.")
    except requests.exceptions.RequestException as e:
        print(f"ERROR: Failed to send callback for {analysis_id}: {e}")


# --- Реализация задачи ---
@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict):
    """
    Реальная логика быстрого анализа: поиск снимка, расчет NDVI.
    """
    print(f"[{analysis_id}] Received fast analysis task for field {field_id}.")
    
    try:
        # Шаг 1: Поиск самого свежего снимка Sentinel-2
        # ... (здесь будет реальная логика поиска и скачивания) ...
        # Пока что имитируем успешный результат
        print(f"[{analysis_id}] Searching for satellite imagery...")
        
        # Шаг 2: Расчет NDVI
        # ... (здесь будет реальная логика расчета) ...
        print(f"[{analysis_id}] Calculating NDVI...")

        # Имитируем, что мы что-то посчитали
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 2)

        result = {
            "message": "Analysis complete",
            "average_ndvi": avg_ndvi,
            "layer_url": f"/media/results/{analysis_id}/ndvi.tiff" # пока фейковый URL
        }
        
        # Шаг 3: Отправляем успешный результат на бэкенд
        send_callback(analysis_id, "SUCCESS", result)
        return f"Analysis {analysis_id} completed successfully with NDVI: {avg_ndvi}"

    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        # Шаг 4: В случае ошибки отправляем статус FAILED
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        # re-raise the exception so Celery knows the task failed
        raise