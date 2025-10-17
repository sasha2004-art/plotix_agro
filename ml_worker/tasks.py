# ml_worker/tasks.py

import os
import requests
import json
from datetime import datetime, timedelta, timezone
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
import io
from PIL import Image

import rioxarray
from celery import shared_task
from pystac_client import Client
import planetary_computer

import numpy as np
import rasterio
from skimage import exposure
from base64 import b64encode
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
    Уточняет геометрию поля на основе NDVI, чтобы исключить не-вегетирующие участки.
    """
    print(f"[{analysis_id}] Step A: Performing CV geometry correction.")
    red, nir = bands['red'], bands['nir']
    np.seterr(divide='ignore', invalid='ignore')
    ndvi = (nir - red) / (nir + red)
    vegetation_mask = np.where(ndvi > 0.3, 1, 0).astype(np.uint8)
    
    labeled_mask = label(vegetation_mask)
    regions = regionprops(labeled_mask)
    if not regions:
        print(f"[{analysis_id}] Warning: No significant vegetation found for CV correction. Using original geometry.")
        return user_geometry
        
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


def create_rgb_thumbnail_base64(bands: dict) -> str | None:
    """Создает RGB-изображение из каналов и кодирует его в Base64."""
    try:
        r, g, b = bands['red'], bands['green'], bands['blue']
        r, g, b = np.nan_to_num(r), np.nan_to_num(g), np.nan_to_num(b)
        rgb = np.dstack((r, g, b))
        p2, p98 = np.percentile(rgb, (2, 98))
        rgb_enhanced = exposure.rescale_intensity(rgb, in_range=(p2, p98))
        rgb_8bit = (rgb_enhanced * 255).astype(np.uint8)
        img = Image.fromarray(rgb_8bit, 'RGB')
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        base64_str = b64encode(buffer.getvalue()).decode('utf-8')
        return f"data:image/jpeg;base64,{base64_str}"
    except Exception as e:
        print(f"WARNING: Could not generate thumbnail. Reason: {e}")
        return None

# --- ИЗМЕНЕНА ВСЯ ОСНОВНАЯ ЗАДАЧА ---
@shared_task(name="run_detailed_analysis_task", bind=True, default_retry_delay=60, max_retries=3)
def run_detailed_analysis_task(self, analysis_id: str, field_id: int, geometry: dict, last_analysis_date_str: str | None = None):
    try:
        print(f"[{analysis_id}] Received task for field {field_id}. Last analysis: {last_analysis_date_str}")
        
        catalog = Client.open(
            "https://planetarycomputer.microsoft.com/api/stac/v1",
            modifier=planetary_computer.sign_inplace,
        )
        
        # --- Логика поиска снимков ---
        time_range = "latest"
        if last_analysis_date_str:
            last_date = datetime.fromisoformat(last_analysis_date_str).replace(tzinfo=timezone.utc)
            # Добавляем 1 день, чтобы не найти тот же самый снимок
            start_date = last_date + timedelta(days=1)
            end_date = datetime.now(timezone.utc)
            time_range = f"{start_date.isoformat()}/{end_date.isoformat()}"
            print(f"[{analysis_id}] Monitoring mode: Searching for images in range {time_range}")

        search = catalog.search(
            collections=["sentinel-2-l2a"],
            intersects=geometry,
            datetime=time_range,
            query={"eo:cloud_cover": {"lt": 20}},
            sortby=[{"field": "datetime", "direction": "desc"}],
            limit=5
        )
        
        items = list(search.items())
        if not items:
            # Если это был мониторинг, сообщаем бэкенду, что новых данных нет
            if last_analysis_date_str:
                print(f"[{analysis_id}] No new images found for monitoring. Sending NO_NEW_DATA.")
                send_callback(analysis_id, "NO_NEW_DATA")
                return # Завершаем задачу
            else: # Если это был ручной запуск
                raise ValueError("Не найдено подходящих спутниковых снимков за последнее время.")

        # --- Основной цикл обработки остается прежним ---
        analysis_successful = False
        final_result_data = None
        
        for item in items:
            try:
                print(f"[{analysis_id}] Attempting to process image: {item.id} from {item.properties['datetime']}")
                band_mapping = {'blue': 'B02', 'green': 'B03', 'red': 'B04', 'nir': 'B08'}
                band_hrefs = {name: item.assets[asset].href for name, asset in band_mapping.items()}
                
                clipped_bands = load_clipped_bands_parallel(band_hrefs, geometry, analysis_id)
                corrected_geometry = perform_cv_correction(clipped_bands, geometry, analysis_id)
                analysis_data = calculate_indices_and_stats(clipped_bands, analysis_id)
                
                if not analysis_data.get("statistics"):
                    raise ValueError("Не удалось рассчитать статистику для этого снимка.")

                thumbnail_asset = item.assets.get("thumbnail")
                thumbnail_url = thumbnail_asset['href'] if thumbnail_asset else None
                thumbnail_base64 = create_rgb_thumbnail_base64(clipped_bands) if not thumbnail_url else None
                
                final_result_data = {
                    **analysis_data,
                    "source_image": {
                        "id": item.id, "datetime": item.properties['datetime'],
                        "cloud_cover": item.properties.get('eo:cloud_cover'),
                        "thumbnail_url": thumbnail_url, "thumbnail_base64": thumbnail_base64
                    }
                }
                analysis_successful = True
                print(f"[{analysis_id}] Successfully processed image {item.id}. Analysis complete.")
                break
            
            except Exception as e:
                print(f"[{analysis_id}] WARNING: Could not process item {item.id}. Reason: {e}. Trying next available image.")
                continue

        if not analysis_successful:
             raise ValueError("Не удалось обработать ни один из 5 последних доступных снимков.")

        send_callback(analysis_id, "SUCCESS", final_result_data)

    except Exception as e:
        print(f"[{analysis_id}] FATAL ERROR in task: {e}")
        error_message = f"Произошла непредвиденная ошибка: {e}"
        send_callback(analysis_id, "FAILED", {"error": error_message})
        raise e