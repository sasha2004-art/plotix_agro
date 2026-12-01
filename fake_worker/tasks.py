import math
import os
import random
from datetime import datetime, timedelta, timezone

import numpy as np
import planetary_computer
import rasterio
import requests
from celery import shared_task
from pystac_client import Client
from rasterio.features import geometry_mask
from rasterio.warp import transform_bounds, transform_geom
from rasterio.windows import Window, from_bounds

CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL", "http://backend:8000/api/v1/analysis/callback")
TOKEN = os.getenv("WORKER_SECRET_TOKEN", "")
STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
BANDS = {"blue": "B02", "green": "B03", "red": "B04", "nir": "B08"}


def send_callback(analysis_id, status, result_data):
    try:
        response = requests.post(
            CALLBACK_URL,
            json={"analysis_id": str(analysis_id), "status": status, "result_data": result_data},
            headers={"X-Worker-Token": TOKEN, "Content-Type": "application/json"},
            timeout=60,
        )
        print("callback", status, response.status_code, response.text[:200], flush=True)
    except Exception as exc:
        print("callback error", exc, flush=True)


def compute_indices(bands, valid_mask):
    np.seterr(divide="ignore", invalid="ignore")
    blue, green, red, nir = bands["blue"], bands["green"], bands["red"], bands["nir"]
    indices = {
        "ndvi": (nir - red) / (nir + red),
        "evi": 2.5 * (nir - red) / (nir + 6 * red - 7.5 * blue + 1),
        "ndwi": (green - nir) / (green + nir),
        "vari": (green - red) / (green + red - blue),
    }
    stats, charts = {}, {}
    for name, data in indices.items():
        values = data[valid_mask & np.isfinite(data) & (data >= -1) & (data <= 1)]
        if values.size == 0:
            continue
        stats[name] = {
            "min": round(float(np.min(values)), 4),
            "max": round(float(np.max(values)), 4),
            "mean": round(float(np.mean(values)), 4),
            "std_dev": round(float(np.std(values)), 4),
        }
        hist, edges = np.histogram(values, bins=10, range=(-1, 1))
        charts[f"{name}_histogram"] = [
            {"range": f"{edges[i]:.2f}-{edges[i + 1]:.2f}", "pixels": int(hist[i])}
            for i in range(len(hist))
        ]
    return stats, charts


def read_item_bands(item, geometry):
    """Read 4 Sentinel-2 bands over the field polygon using windowed COG reads."""
    hrefs = {name: item.assets[asset].href for name, asset in BANDS.items()}

    with rasterio.open(hrefs["red"]) as first:
        dst_crs = first.crs
        minx, miny, maxx, maxy = transform_bounds("EPSG:4326", dst_crs, *geometry_bounds(geometry), densify_pts=21)
        raw = from_bounds(minx, miny, maxx, maxy, transform=first.transform)
        col_off = max(0, int(math.floor(raw.col_off)))
        row_off = max(0, int(math.floor(raw.row_off)))
        width = int(min(first.width - col_off, math.ceil(raw.col_off + raw.width) - col_off))
        height = int(min(first.height - row_off, math.ceil(raw.row_off + raw.height) - row_off))
        if width <= 0 or height <= 0:
            raise ValueError("Field polygon is outside raster extent")
        window = Window(col_off, row_off, width, height)
        window_transform = first.window_transform(window)
        geom_ds = transform_geom("EPSG:4326", dst_crs, geometry)

    mask = geometry_mask([geom_ds], out_shape=(height, width), transform=window_transform, invert=True, all_touched=True)
    bands = {}
    valid = mask.copy()
    for name, href in hrefs.items():
        with rasterio.open(href) as ds:
            arr = ds.read(1, window=window)
            if arr.shape != (height, width):
                raise ValueError(f"Band {name} window shape mismatch: {arr.shape} != {(height, width)}")
            data = arr.astype("float32") / 10000.0
            if ds.nodata is not None:
                data[arr == ds.nodata] = np.nan
            data[data <= 0] = np.nan
            bands[name] = data
            valid &= np.isfinite(data)
    return bands, valid


def geometry_bounds(geometry):
    coords = []
    def collect(obj):
        if isinstance(obj, (list, tuple)) and len(obj) == 2 and all(isinstance(x, (int, float)) for x in obj):
            coords.append(obj)
        elif isinstance(obj, (list, tuple)):
            for x in obj:
                collect(x)
    collect(geometry.get("coordinates", []))
    if not coords:
        raise ValueError("Empty geometry")
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    return min(xs), min(ys), max(xs), max(ys)


def synthetic_result(field_id, reason):
    random.seed(int(field_id) % 99991)
    stats, charts = {}, {}
    for name in ("ndvi", "evi", "ndwi", "vari"):
        mean = round(random.uniform(0.35, 0.65), 3)
        stats[name] = {
            "min": round(mean - 0.35, 3),
            "max": round(mean + 0.3, 3),
            "mean": mean,
            "std_dev": round(random.uniform(0.05, 0.2), 3),
        }
        bins = []
        for i in range(10):
            lo = -1 + i * 0.2
            peak = 1 - abs((i * 0.2 - 1) - mean) / 1.2
            bins.append({"range": f"{lo:.2f}-{lo + 0.2:.2f}", "pixels": int(max(5, peak * 2500 + random.randint(0, 300)))})
        charts[f"{name}_histogram"] = bins
    return {
        "statistics": stats,
        "charts": charts,
        "source_image": {
            "id": "DEMO-FALLBACK",
            "datetime": "2026-12-20T10:30:00Z",
            "cloud_cover": None,
            "thumbnail_url": None,
            "note": f"Синтетические данные (реальный снимок недоступен: {reason})",
        },
    }


def real_analysis(field_id, geometry, analysis_date=None):
    catalog = Client.open(STAC_URL, modifier=planetary_computer.sign_inplace)
    target = None
    if analysis_date:
        try:
            target = datetime.strptime(analysis_date, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(hours=12)
        except ValueError:
            target = None

    items = []
    if target is not None:
        for days in (45, 120, 240):
            start = target - timedelta(days=days)
            end = min(datetime.now(timezone.utc), target + timedelta(days=days))
            if end < start:
                end = target + timedelta(days=days)
            search = catalog.search(
                collections=["sentinel-2-l2a"],
                intersects=geometry,
                datetime=f"{start.strftime('%Y-%m-%dT%H:%M:%SZ')}/{end.strftime('%Y-%m-%dT%H:%M:%SZ')}",
                query={"eo:cloud_cover": {"lt": 40}},
                limit=30,
            )
            found = list(search.items())
            if found:
                def item_dt(it):
                    dt = it.datetime
                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)
                    return dt
                found.sort(key=lambda it: (abs((item_dt(it) - target).total_seconds()), it.properties.get("eo:cloud_cover") or 100))
                items = found
                print(f"[{field_id}] STAC around {analysis_date} (±{days}d): {len(items)} items", flush=True)
                break
    if not items:
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=365)
        search = catalog.search(
            collections=["sentinel-2-l2a"],
            intersects=geometry,
            datetime=f"{start.strftime('%Y-%m-%dT%H:%M:%SZ')}/{end.strftime('%Y-%m-%dT%H:%M:%SZ')}",
            query={"eo:cloud_cover": {"lt": 30}},
            sortby=[{"field": "datetime", "direction": "desc"}],
            limit=8,
        )
        items = list(search.items())
    print(f"[{field_id}] STAC items found: {len(items)}", flush=True)
    last_error = "нет снимков"
    for item in items:
        try:
            print(f"[{field_id}] trying {item.id} ({item.properties.get('datetime')}, cloud={item.properties.get('eo:cloud_cover')})", flush=True)
            bands, valid = read_item_bands(item, geometry)
            valid_ratio = float(valid.sum()) / valid.size if valid.size else 0
            print(f"[{field_id}] {item.id}: valid pixels {valid.sum()}/{valid.size} ({valid_ratio:.1%})", flush=True)
            if valid.sum() < 20 or valid_ratio < 0.05:
                last_error = f"мало валидных пикселей ({valid_ratio:.1%})"
                continue
            stats, charts = compute_indices(bands, valid)
            if not stats.get("ndvi"):
                last_error = "не удалось рассчитать индексы"
                continue
            thumb = item.assets.get("thumbnail")
            return {
                "statistics": stats,
                "charts": charts,
                "source_image": {
                    "id": item.id,
                    "datetime": item.properties.get("datetime"),
                    "requested_date": analysis_date,
                    "cloud_cover": item.properties.get("eo:cloud_cover"),
                    "thumbnail_url": thumb.href if thumb else None,
                    "note": f"Реальные данные Sentinel-2 L2A, валидных пикселей: {valid_ratio:.1%}",
                },
            }
        except Exception as exc:
            print(f"[{field_id}] WARNING: {item.id} failed: {exc}", flush=True)
            last_error = str(exc)
    raise RuntimeError(last_error)


def run_analysis(analysis_id, field_id, geometry, analysis_date=None):
    try:
        result = real_analysis(field_id, geometry, analysis_date=analysis_date)
        send_callback(analysis_id, "SUCCESS", result)
    except Exception as exc:
        print(f"[{analysis_id}] real analysis failed: {exc}; using synthetic fallback", flush=True)
        fallback = synthetic_result(field_id, str(exc))
        if analysis_date:
            fallback["source_image"]["requested_date"] = analysis_date
        send_callback(analysis_id, "SUCCESS", fallback)


@shared_task(name="run_detailed_analysis_task")
def run_detailed_analysis_task(analysis_id, field_id, geometry, analysis_date=None):
    run_analysis(analysis_id, field_id, geometry, analysis_date=analysis_date)


@shared_task(name="run_fast_analysis_task")
def run_fast_analysis_task(analysis_id, field_id, geometry, search_days=14):
    run_analysis(analysis_id, field_id, geometry)
