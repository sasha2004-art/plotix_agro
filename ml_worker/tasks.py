# ml_worker/tasks.py

import os
import requests
import json
from datetime import datetime, timedelta
import warnings

from celery import shared_task
from pystac_client import Client
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.mask import mask
from skimage.measure import label, regionprops
from shapely.geometry import shape, mapping

# --- Конфигурация ---
STAC_API_URL = "https://earth-search.aws.element84.com/v1"
CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
WORKER_TOKEN = os.getenv("WORKER_SECRET_TOKEN")

warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)

# --- Вспомогательные функции ---

def send_callback(analysis_id, status, result_data=None):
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
        print(f"[{analysis_id}] Sending callback to {CALLBACK_URL} with status {status}.")
        response = requests.post(CALLBACK_URL, json=payload, headers=headers)
        response.raise_for_status()
        print(f"[{analysis_id}] Callback sent successfully with status {status}.")
    except requests.exceptions.RequestException as e:
        print(f"[{analysis_id}] ERROR: Failed to send callback: {e}")
        if hasattr(e, 'response') and e.response:
            print(f"[{analysis_id}] Response body: {e.response.text}")

def search_sentinel2_item(geometry: dict, search_days: int = 90) -> dict | None:
    stac_client = Client.open(STAC_API_URL)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=search_days)
    date_range = f"{start_date.strftime('%Y-%m-%dT%H:%M:%SZ')}/{end_date.strftime('%Y-%m-%dT%H:%M:%SZ')}"

    search_params = {
        "collections": ["sentinel-2-l2a"],
        "intersects": geometry,
        "datetime": date_range,
        "query": {"eo:cloud_cover": {"lt": 20}},
        "sortby": [
            {"field": "properties.eo:cloud_cover", "direction": "asc"},
            {"field": "properties.datetime", "direction": "desc"}
        ],
        "limit": 1
    }
    
    search_result = stac_client.search(**search_params)
    items = list(search_result.items())
    
    return items[0] if items else None

def perform_cv_correction(bands: dict, user_geometry: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step A: Performing CV geometry correction.")
    b4 = bands['red']
    b8 = bands['nir']
    
    with rasterio.open(b4) as src:
        transform = src.transform
    
    red = rasterio.open(b4).read(1).astype(float)
    nir = rasterio.open(b8).read(1).astype(float)
    
    np.seterr(divide='ignore', invalid='ignore')
    ndvi = (nir - red) / (nir + red)
    
    vegetation_mask = np.where(ndvi > 0.3, 1, 0).astype(np.uint8)
    
    labeled_mask = label(vegetation_mask)
    regions = regionprops(labeled_mask)
    
    if not regions:
        print(f"[{analysis_id}] Warning: No vegetation found for CV correction. Using original geometry.")
        return user_geometry

    largest_region = max(regions, key=lambda r: r.area)
    
    corrected_mask = np.zeros_like(vegetation_mask, dtype=np.uint8)
    corrected_mask[labeled_mask == largest_region.label] = 1
    
    shapes = rasterio.features.shapes(corrected_mask, transform=transform)
    polygons = [s for s, v in shapes if v == 1]
    
    if not polygons:
        print(f"[{analysis_id}] Warning: Could not vectorize largest component. Using original geometry.")
        return user_geometry
        
    return polygons[0]


def calculate_indices_and_stats(bands: dict, geometry: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step B: Calculating indices and statistics.")
    
    masked_bands = {}
    for band_name, band_path in bands.items():
        with rasterio.open(band_path) as src:
            out_image, _ = mask(src, [geometry], crop=True)
            masked_bands[band_name] = out_image[0].astype(float)

    for band_name in masked_bands:
        masked_bands[band_name][masked_bands[band_name] <= 0] = np.nan
        
    b2 = masked_bands['blue']
    b3 = masked_bands['green']
    b4 = masked_bands['red']
    b8 = masked_bands['nir']

    np.seterr(divide='ignore', invalid='ignore')
    indices = {
        'ndvi': (b8 - b4) / (b8 + b4),
        'evi': 2.5 * ((b8 - b4) / (b8 + 6 * b4 - 7.5 * b2 + 10000)),
        'ndwi': (b3 - b8) / (b3 + b8),
        'vari': (b3 - b4) / (b3 + b4)
    }

    statistics = {}
    charts = {}

    for name, data in indices.items():
        valid_data = data[~np.isnan(data) & np.isfinite(data)]
        if valid_data.size == 0: continue
            
        statistics[name] = {
            'min': float(np.min(valid_data)),
            'max': float(np.max(valid_data)),
            'mean': float(np.mean(valid_data)),
            'std_dev': float(np.std(valid_data))
        }
        
        hist, bin_edges = np.histogram(valid_data, bins=10)
        charts[f'{name}_histogram'] = [
            {"range": f"{bin_edges[i]:.2f}-{bin_edges[i+1]:.2f}", "pixels": int(h)}
            for i, h in enumerate(hist)
        ]

    return {"statistics": statistics, "charts": charts}


def get_llm_interpretation(stats: dict, analysis_id: str) -> dict:
    print(f"[{analysis_id}] Step C: Simulating LLM interpretation.")
    
    ndvi_mean = stats.get('ndvi', {}).get('mean', 0)
    ndwi_mean = stats.get('ndwi', {}).get('mean', 0)
    
    summary = ""
    recommendations = []
    
    if ndvi_mean > 0.7:
        summary = "Высокая плотность и здоровье растительности на большей части поля."
        recommendations.append("Продолжайте текущие агротехнические мероприятия.")
    elif 0.4 < ndvi_mean <= 0.7:
        summary = "Умеренная вегетация с возможной неоднородностью."
        recommendations.append("Оценить равномерность внесения удобрений и полива.")
    else:
        summary = "Наблюдается слабая вегетация или стресс растений."
        recommendations.append("Рекомендуется провести полевой осмотр для выявления причин (вредители, болезни, недостаток питания).")

    if ndwi_mean < -0.1:
        summary += " При этом наблюдаются признаки потенциального водного стресса."
        recommendations.append("Проверить систему полива и влажность почвы в зонах с низким NDWI.")
    elif ndwi_mean > 0.2:
        summary += " Некоторые участки могут быть избыточно увлажнены."
        recommendations.append("Проверить дренажную систему и избегать переувлажнения.")
        
    return {"summary": summary, "recommendations": recommendations}


def determine_health_status(stats: dict) -> str:
    ndvi_mean = stats.get('ndvi', {}).get('mean', 0)
    
    if ndvi_mean > 0.65:
        return "GOOD"
    if ndvi_mean > 0.4:
        return "NEEDS_ATTENTION"
    return "POOR"

@shared_task(name="run_detailed_analysis_task", bind=True, max_retries=3)
def run_detailed_analysis_task(self, analysis_id: str, field_id: int, geometry: dict):
    print(f"[{analysis_id}] Received detailed analysis task for field {field_id}.")
    try:
        item = search_sentinel2_item(geometry)
        if not item:
            raise ValueError("Не найдено подходящих спутниковых снимков. Попробуйте позже.")

        print(f"[{analysis_id}] Found image: {item.id} from {item.properties['datetime']}")

        required_bands = {'blue': 'blue', 'green': 'green', 'red': 'red', 'nir': 'nir'}
        
        # --- ИЗМЕНЕНИЕ ЗДЕСЬ ---
        # Раньше: item.assets[asset_name]
        # Теперь: item.assets[name] - используем правильный ключ 'blue', 'green' и т.д.
        band_hrefs = {
            name: item.assets[name].href
            for name in required_bands.keys()
        }
        
        corrected_geometry = perform_cv_correction(band_hrefs, geometry, analysis_id)
        analysis_data = calculate_indices_and_stats(band_hrefs, corrected_geometry, analysis_id)
        
        if not analysis_data.get("statistics"):
             raise ValueError("Не удалось рассчитать статистику. Возможно, поле находится за пределами снимка.")

        health_status = determine_health_status(analysis_data["statistics"])
        interpretation = get_llm_interpretation(analysis_data["statistics"], analysis_id)
        
        final_result = {
            "corrected_geometry": mapping(shape(corrected_geometry)),
            "statistics": analysis_data["statistics"],
            "charts": analysis_data["charts"],
            "health_status": health_status,
            "interpretation": interpretation,
            "source_image": {
                "id": item.id,
                "datetime": item.properties['datetime'],
                "cloud_cover": item.properties['eo:cloud_cover']
            }
        }
        
        send_callback(analysis_id, "SUCCESS", final_result)
        return f"Analysis {analysis_id} completed successfully."

    except Exception as e:
        print(f"[{analysis_id}] FAILED. Error: {e}")
        error_result = {"error": str(e)}
        send_callback(analysis_id, "FAILED", error_result)
        raise self.retry(exc=e, countdown=60)

# Старая задача остается без изменений
@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id: str, field_id: int, geometry: dict, search_days: int):
    print(f"[{analysis_id}] Received task for field {field_id}, searching last {search_days} days.")
    try:
        item = search_sentinel2_item(geometry, search_days)
        if not item:
            print(f"[{analysis_id}] No imagery found for the last {search_days} days.")
            result = {"status": "not_found", "message": f"Снимки за последние {search_days} дней не найдены."}
            send_callback(analysis_id, "SUCCESS", result)
            return f"Analysis {analysis_id} finished: No imagery found."
        
        cloud_cover = item.properties.get("eo:cloud_cover", "N/A")
        collected_date = item.properties["datetime"]
        print(f"[{analysis_id}] Found imagery. Date: {collected_date}, Clouds: {cloud_cover}%")
        avg_ndvi = round(np.random.uniform(0.2, 0.8), 3)
        result = {
            "status": "found",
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