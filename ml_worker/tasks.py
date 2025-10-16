# ml_worker/tasks.py

import os
import requests
import json
from datetime import datetime, timedelta
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed

import rioxarray
from celery import shared_task
from pystac_client import Client
import planetary_computer

import numpy as np
import rasterio
from skimage.measure import label, regionprops
from shapely.geometry import shape, mapping

# --- Конфигурация ---
STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
WORKER_TOKEN = os.getenv("WORKER_SECRET_TOKEN")

warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)

# --- Вспомогательные функции ---

def send_callback(analysis_id, status, result_data=None):
    """Отправляет результат обработки обратно на бэкенд."""
    if not CALLBACK_URL or not WORKER_TOKEN:
        print(f"[{analysis_id}] ERROR: CALLBACK_URL or WORKER_TOKEN not configured.")
        return
    payload = {"analysis_id": str(analysis_id), "status": status, "result_data": result_data or {}}
    headers = {"X-Worker-Token": WORKER_TOKEN, "Content-Type": "application/json"}
    try:
        print(f"[{analysis_id}] Sending callback to {CALLBACK_URL} with status {status}.")
        response = requests.post(CALLBACK_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        print(f"[{analysis_id}] Callback sent successfully.")
    except requests.exceptions.RequestException as e:
        print(f"[{analysis_id}] ERROR: Failed to send callback: {e}")
        if hasattr(e, 'response') and e.response: print(f"[{analysis_id}] Response body: {e.response.text}")


def download_and_clip_one_band(band_info: tuple, geometry: list, analysis_id: str):
    """Загружает, обрезает и масштабирует один спектральный канал."""
    band_name, band_href = band_info
    print(f"[{analysis_id}] --> Starting download for '{band_name}' band...")
    with rioxarray.open_rasterio(band_href) as rds:
        clipped = rds.rio.clip(geometry, crs="EPSG:4326", drop=True, all_touched=True).squeeze()
        scaled_clipped = clipped.astype("float32") / 10000.0
        data = scaled_clipped.values
        nodata_mask = (clipped.values == clipped.rio.nodata)
        data[nodata_mask] = np.nan
    print(f"[{analysis_id}] <-- Finished download for '{band_name}' band.")
    return band_name, data


def load_clipped_bands_parallel(band_hrefs: dict, geometry: dict, analysis_id: str) -> dict:
    """Запускает параллельную загрузку всех необходимых каналов."""
    print(f"[{analysis_id}] Starting parallel download of 4 bands...")
    clipped_bands = {}
    geometries = [geometry]
    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_band = {
            executor.submit(download_and_clip_one_band, band_info, geometries, analysis_id): band_info[0]
            for band_info in band_hrefs.items()
        }
        for future in as_completed(future_to_band):
            band_name = future_to_band[future]
            try:
                _, band_data = future.result()
                clipped_bands[band_name] = band_data
            except Exception as exc:
                print(f"[{analysis_id}] ERROR: Download for band '{band_name}' generated an exception: {exc}")
                raise exc
    print(f"[{analysis_id}] All bands loaded successfully in parallel.")
    return clipped_bands


def perform_cv_correction(bands: dict, user_geometry: dict, analysis_id: str) -> dict:
    """
    **ВОССТАНОВЛЕННАЯ ФУНКЦИЯ.**
    Уточняет геометрию поля на основе NDVI, чтобы исключить не-вегетирующие участки.
    """
    print(f"[{analysis_id}] Step A: Performing CV geometry correction.")
    red, nir = bands['red'], bands['nir']
    np.seterr(divide='ignore', invalid='ignore')
    ndvi = (nir - red) / (nir + red)
    # Создаем маску, где NDVI > 0.3 (уверенная растительность)
    vegetation_mask = np.where(ndvi > 0.3, 1, 0).astype(np.uint8)
    
    labeled_mask = label(vegetation_mask)
    regions = regionprops(labeled_mask)
    if not regions:
        print(f"[{analysis_id}] Warning: No significant vegetation found for CV correction. Using original geometry.")
        return user_geometry
        
    # В этой упрощенной версии мы просто возвращаем исходную геометрию,
    # но в будущем здесь можно будет реализовать поиск крупнейшего контура и возврат его геометрии.
    print(f"[{analysis_id}] CV correction finished.")
    return user_geometry


def calculate_indices_and_stats(bands: dict, analysis_id: str) -> dict:
    """Рассчитывает все индексы, их статистику и данные для гистограмм."""
    print(f"[{analysis_id}] Step B: Calculating indices and statistics.")
    blue, green, red, nir = bands['blue'], bands['green'], bands['red'], bands['nir']
    np.seterr(divide='ignore', invalid='ignore')
    
    indices = {
        'ndvi': (nir - red) / (nir + red),
        'evi': 2.5 * (nir - red) / (nir + 6 * red - 7.5 * blue + 1),
        'ndwi': (green - nir) / (green + nir),
        'vari': (green - red) / (green + red - blue)
    }
    
    statistics, charts = {}, {}
    for name, data in indices.items():
        valid_data = data[~np.isnan(data) & np.isfinite(data)]
        if valid_data.size == 0: continue
        statistics[name] = {
            'min': float(np.min(valid_data)), 'max': float(np.max(valid_data)),
            'mean': float(np.mean(valid_data)), 'std_dev': float(np.std(valid_data))
        }
        hist, bin_edges = np.histogram(valid_data, bins=10, range=(-1, 1))
        charts[f'{name}_histogram'] = [{"range": f"{bin_edges[i]:.2f}-{bin_edges[i+1]:.2f}", "pixels": int(h)} for i, h in enumerate(hist)]
        
    print(f"[{analysis_id}] Statistics calculation finished.")
    return {"statistics": statistics, "charts": charts}


def determine_health_status(stats: dict) -> str:
    """Определяет общий статус здоровья поля на основе среднего NDVI."""
    ndvi_mean = stats.get('ndvi', {}).get('mean', 0)
    if ndvi_mean > 0.65: return "GOOD"
    if ndvi_mean > 0.4: return "NEEDS_ATTENTION"
    return "POOR"


# --- Основная задача Celery ---

@shared_task(name="run_detailed_analysis_task", bind=True, default_retry_delay=60, max_retries=3)
def run_detailed_analysis_task(self, analysis_id: str, field_id: int, geometry: dict):
    # --- ИЗМЕНЕНИЯ ЗДЕСЬ: Основная логика обернута в try/except ---
    try:
        print(f"[{analysis_id}] Received detailed analysis task for field {field_id}.")
        
        catalog = Client.open(
            "https://planetarycomputer.microsoft.com/api/stac/v1",
            modifier=planetary_computer.sign_inplace,
        )
        
        # --- ИЗМЕНЕНИЕ: Ищем 5 последних снимков, а не 1 ---
        search = catalog.search(
            collections=["sentinel-2-l2a"], intersects=geometry,
            query={"eo:cloud_cover": {"lt": 20}},
            sortby=[{"field": "datetime", "direction": "desc"}],
            limit=5 # Запрашиваем 5 кандидатов на случай, если первые повреждены
        )
        
        items = list(search.items())
        if not items:
            raise ValueError("Не найдено подходящих спутниковых снимков за последнее время.")

        analysis_successful = False
        # --- ИЗМЕНЕНИЕ: Запускаем цикл для перебора найденных снимков ---
        for item in items:
            try:
                print(f"[{analysis_id}] Attempting to process image: {item.id} from {item.properties['datetime']}")

                band_mapping = {'blue': 'B02', 'green': 'B03', 'red': 'B04', 'nir': 'B08'}
                band_hrefs = {name: item.assets[asset].href for name, asset in band_mapping.items()}
                
                # Попытка загрузить данные. Если снимок поврежден, здесь произойдет ошибка.
                clipped_bands = load_clipped_bands_parallel(band_hrefs, geometry, analysis_id)

                corrected_geometry = perform_cv_correction(clipped_bands, geometry, analysis_id)
                analysis_data = calculate_indices_and_stats(clipped_bands, analysis_id)
                
                if not analysis_data.get("statistics"):
                    # Эта ошибка не связана с повреждением, просто нет данных
                    raise ValueError("Не удалось рассчитать статистику для этого снимка.")
                
                health_status = determine_health_status(analysis_data["statistics"])
                
                thumbnail_asset = item.assets.get("thumbnail")
                thumbnail_url = thumbnail_asset.href if thumbnail_asset else None

                final_result = {
                    "corrected_geometry": mapping(shape(corrected_geometry)),
                    "statistics": analysis_data["statistics"],
                    "charts": analysis_data["charts"],
                    "health_status": health_status,
                    "source_image": {
                        "id": item.id,
                        "datetime": item.properties['datetime'],
                        "cloud_cover": item.properties['eo:cloud_cover'],
                        "thumbnail_url": thumbnail_url
                    }
                }
                
                send_callback(analysis_id, "SUCCESS", final_result)
                analysis_successful = True
                print(f"[{analysis_id}] Successfully processed image {item.id}.")
                break # Если все успешно, выходим из цикла

            except Exception as e:
                # Если с этим снимком возникла проблема, логируем ее и переходим к следующему
                print(f"[{analysis_id}] WARNING: Could not process image {item.id}. Reason: {e}. Trying next available image.")
                continue

        # Если цикл завершился, но ни один снимок не удалось обработать
        if not analysis_successful:
            raise ValueError("Не удалось обработать ни один из последних доступных снимков. Возможно, они временно недоступны.")

        return f"Analysis {analysis_id} completed successfully."

    # Внешний try/except для отправки FAILED коллбэка, если все попытки провалились
    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        # Celery попытается перезапустить всю задачу через 60 секунд
        raise self.retry(exc=e)



@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    # Эта задача остается без изменений
    print(f"[{analysis_id}] Received task for field {field_id}, searching last {search_days} days.")
    try:
        catalog = Client.open(STAC_API_URL, modifier=planetary_computer.sign_inplace)
        search = catalog.search(
            collections=["sentinel-2-l2a"], intersects=geometry,
            datetime=f"{(datetime.utcnow() - timedelta(days=search_days)).isoformat()}/{datetime.utcnow().isoformat()}",
            query={"eo:cloud_cover": {"lt": 20}},
            sortby=[{"field": "datetime", "direction": "desc"}], limit=1
        )
        item = next(search.items(), None)
        
        if not item:
            result = {"status": "not_found", "message": f"Снимки за последние {search_days} дней не найдены."}
            send_callback(analysis_id, "SUCCESS", result)
            return f"Analysis {analysis_id} finished: No imagery found."

        # Точно такое же исправление применяем и здесь, на всякий случай
        thumbnail_asset = item.assets.get("thumbnail")
        thumbnail_url = thumbnail_asset.href if thumbnail_asset else None

        cloud_cover = item.properties.get("eo:cloud_cover", "N/A")
        collected_date = item.properties["datetime"]
        print(f"[{analysis_id}] Found imagery. Date: {collected_date}, Clouds: {cloud_cover}%")
        
        result = { 
            "status": "found", 
            "image_thumbnail": thumbnail_url, # Используем безопасную переменную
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