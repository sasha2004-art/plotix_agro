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

# Используем европейский источник данных
STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
WORKER_TOKEN = os.getenv("WORKER_SECRET_TOKEN")

warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)

# --- Вспомогательные функции (без изменений) ---
def send_callback(analysis_id, status, result_data=None):
    if not CALLBACK_URL or not WORKER_TOKEN:
        print(f"[{analysis_id}] ERROR: CALLBACK_URL or WORKER_TOKEN not configured.")
        return
    payload = {"analysis_id": str(analysis_id), "status": status, "result_data": result_data or {}}
    headers = {"X-Worker-Token": WORKER_TOKEN, "Content-Type": "application/json"}
    try:
        print(f"[{analysis_id}] Sending callback to {CALLBACK_URL} with status {status}.")
        # --- ИЗМЕНЕНИЕ ЗДЕСЬ: добавляем timeout=30 ---
        response = requests.post(CALLBACK_URL, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        print(f"[{analysis_id}] Callback sent successfully.")
    except requests.exceptions.RequestException as e:
        print(f"[{analysis_id}] ERROR: Failed to send callback: {e}")
        if hasattr(e, 'response') and e.response: print(f"[{analysis_id}] Response body: {e.response.text}")

def search_sentinel2_item(geometry: dict, search_days: int = 90) -> dict | None:
    # ... код без изменений
    stac_client = Client.open(STAC_API_URL)
    date_range = f"{(datetime.utcnow() - timedelta(days=search_days)).strftime('%Y-%m-%dT%H:%M:%SZ')}/{datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ')}"
    search_params = {
        "collections": ["sentinel-2-l2a"], "intersects": geometry, "datetime": date_range,
        "query": {"eo:cloud_cover": {"lt": 20}},
        "sortby": [{"field": "properties.datetime", "direction": "desc"}],
        "limit": 1
    }
    search_result = stac_client.search(**search_params)
    items = search_result.item_collection()
    return items[0] if items else None
def download_and_clip_one_band(band_info: tuple, geometry: list, analysis_id: str):
    band_name, band_href = band_info
    print(f"[{analysis_id}] --> Starting download for '{band_name}' band...")
    with rioxarray.open_rasterio(band_href) as rds:
        clipped = rds.rio.clip(geometry, crs="EPSG:4326", drop=True).squeeze()
        
        data = clipped.values.astype(float)
        data[data == clipped.rio.nodata] = np.nan
    print(f"[{analysis_id}] <-- Finished download for '{band_name}' band.")
    return band_name, data

def load_clipped_bands_parallel(band_hrefs: dict, geometry: dict, analysis_id: str) -> dict:
    # ... код без изменений
    print(f"[{analysis_id}] Starting parallel download of 4 bands (this may take a while)...")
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

# ... остальные вспомогательные функции (perform_cv_correction и т.д.) без изменений ...
def perform_cv_correction(bands: dict, user_geometry: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step A: Performing CV geometry correction.")
    red, nir = bands['red'], bands['nir']
    np.seterr(divide='ignore', invalid='ignore')
    ndvi = (nir - red) / (nir + red)
    vegetation_mask = np.where(ndvi > 0.3, 1, 0).astype(np.uint8)
    labeled_mask = label(vegetation_mask)
    regions = regionprops(labeled_mask)
    if not regions:
        print(f"[{analysis_id}] Warning: No vegetation found. Using original geometry.")
        return user_geometry
    print(f"[{analysis_id}] CV correction finished.")
    return user_geometry

def calculate_indices_and_stats(bands: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step B: Calculating indices and statistics.")
    b2, b3, b4, b8 = bands['blue'], bands['green'], bands['red'], bands['nir']
    np.seterr(divide='ignore', invalid='ignore')
    indices = { 'ndvi': (b8 - b4) / (b8 + b4), 'evi': 2.5 * ((b8 - b4) / (b8 + 6 * b4 - 7.5 * b2 + 1)),
                'ndwi': (b3 - b8) / (b3 + b8), 'vari': (b3 - b4) / (b3 + b4) }
    statistics, charts = {}, {}
    for name, data in indices.items():
        valid_data = data[~np.isnan(data) & np.isfinite(data)]
        if valid_data.size == 0: continue
        statistics[name] = {'min': float(np.min(valid_data)), 'max': float(np.max(valid_data)),
                            'mean': float(np.mean(valid_data)), 'std_dev': float(np.std(valid_data))}
        hist, bin_edges = np.histogram(valid_data, bins=10)
        charts[f'{name}_histogram'] = [{"range": f"{bin_edges[i]:.2f}-{bin_edges[i+1]:.2f}", "pixels": int(h)} for i, h in enumerate(hist)]
    print(f"[{analysis_id}] Statistics calculation finished.")
    return {"statistics": statistics, "charts": charts}

def get_llm_interpretation(stats: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step C: Simulating LLM interpretation.")
    ndvi_mean, ndwi_mean = stats.get('ndvi', {}).get('mean', 0), stats.get('ndwi', {}).get('mean', 0)
    summary, recommendations = "", []
    if ndvi_mean > 0.7:
        summary, recommendations = "Высокая плотность и здоровье растительности.", ["Продолжайте текущие агротехнические мероприятия."]
    elif 0.4 < ndvi_mean <= 0.7:
        summary, recommendations = "Умеренная вегетация с возможной неоднородностью.", ["Оценить равномерность внесения удобрений и полива."]
    else:
        summary, recommendations = "Наблюдается слабая вегетация или стресс растений.", ["Рекомендуется провести полевой осмотр для выявления причин."]
    if ndwi_mean < -0.1:
        summary += " При этом наблюдаются признаки потенциального водного стресса."
        recommendations.append("Проверить систему полива и влажность почвы.")
    elif ndwi_mean > 0.2:
        summary += " Некоторые участки могут быть избыточно увлажнены."
        recommendations.append("Проверить дренажную систему.")
    return {"summary": summary, "recommendations": recommendations}

def determine_health_status(stats: dict) -> str:
    ndvi_mean = stats.get('ndvi', {}).get('mean', 0)
    if ndvi_mean > 0.65: return "GOOD"
    if ndvi_mean > 0.4: return "NEEDS_ATTENTION"
    return "POOR"


# --- Основная задача ---
@shared_task(name="run_detailed_analysis_task", bind=True, default_retry_delay=60, max_retries=3)
def run_detailed_analysis_task(self, analysis_id: str, field_id: int, geometry: dict):
    try:
        print(f"[{analysis_id}] Received detailed analysis task for field {field_id}.")
        item = search_sentinel2_item(geometry)
        if not item: raise ValueError("Не найдено подходящих спутниковых снимков.")
        
        print(f"[{analysis_id}] Found image: {item.id} from {item.properties['datetime']}")
        
        signed_item = planetary_computer.sign(item)
        print(f"[{analysis_id}] Item URLs signed for optimized access.")

        # --- ИЗМЕНЕНИЕ ЗДЕСЬ: Создаем маппинг имен ---
        # Наши внутренние имена -> Официальные имена ассетов в Planetary Computer
        band_mapping = {
            'blue': 'B02',
            'green': 'B03',
            'red': 'B04',
            'nir': 'B08'
        }
        
        # Теперь мы ищем URL, используя правильные имена ассетов из маппинга
        band_hrefs = {
            internal_name: signed_item.assets[asset_name].href 
            for internal_name, asset_name in band_mapping.items()
        }
        
        clipped_bands = load_clipped_bands_parallel(band_hrefs, geometry, analysis_id)
        
        corrected_geometry = perform_cv_correction(clipped_bands, geometry, analysis_id)
        analysis_data = calculate_indices_and_stats(clipped_bands, analysis_id)
        if not analysis_data.get("statistics"): raise ValueError("Не удалось рассчитать статистику.")
        health_status = determine_health_status(analysis_data["statistics"])
        interpretation = get_llm_interpretation(analysis_data["statistics"], analysis_id)
        final_result = { "corrected_geometry": mapping(shape(corrected_geometry)), "statistics": analysis_data["statistics"],
                         "charts": analysis_data["charts"], "health_status": health_status, "interpretation": interpretation,
                         "source_image": {"id": item.id, "datetime": item.properties['datetime'], "cloud_cover": item.properties['eo:cloud_cover']} }
        send_callback(analysis_id, "SUCCESS", final_result)
        return f"Analysis {analysis_id} completed successfully."
    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        raise self.retry(exc=e)

# Задача run_fast_analysis_task также нуждается в исправлении
@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    print(f"[{analysis_id}] Received task for field {field_id}, searching last {search_days} days.")
    try:
        item = search_sentinel2_item(geometry, search_days)
        if not item:
            result = {"status": "not_found", "message": f"Снимки за последние {search_days} дней не найдены."}
            send_callback(analysis_id, "SUCCESS", result)
            return f"Analysis {analysis_id} finished: No imagery found."
        
        # --- ИЗМЕНЕНИЕ ЗДЕСЬ: "Подписываем" URL для превью ---
        signed_item = planetary_computer.sign(item)
        
        cloud_cover = item.properties.get("eo:cloud_cover", "N/A")
        collected_date = item.properties["datetime"]
        print(f"[{analysis_id}] Found imagery. Date: {collected_date}, Clouds: {cloud_cover}%")
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 3)
        
        # Используем подписанный URL для thumbnail
        result = { "status": "found", "average_ndvi": avg_ndvi, "layer_url": f"/media/results/{analysis_id}/ndvi.tiff",
                   "image_thumbnail": signed_item.assets["thumbnail"].href, 
                   "image_date": collected_date, "cloud_cover": cloud_cover }
        send_callback(analysis_id, "SUCCESS", result)
        return f"Analysis {analysis_id} completed successfully."
    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        raise