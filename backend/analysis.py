# backend/analysis.py

import os
import json
import base64
from datetime import datetime
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Header, Query, UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy.orm import Session

import crud
import schemas
from database import SessionLocal
from auth import get_current_user
from tasks import trigger_fast_analysis_task, trigger_detailed_analysis_task
from websocket_manager import manager
from llm_service import get_interpretation_from_llm, analyze_field_photo

router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
class WorkerCallbackData(BaseModel):
    analysis_id: UUID
    status: str
    result_data: dict | None = None

def _is_dormant_season(observation_date: str | None = None) -> bool:
    """Поздняя осень / зима / ранняя весна: низкий NDVI естественен."""
    try:
        month = int(str(observation_date)[5:7]) if observation_date else datetime.utcnow().month
    except (ValueError, TypeError, IndexError):
        month = datetime.utcnow().month
    return month == 11 or month in (12, 1, 2, 3)


def determine_potential_problems(statistics: dict, observation_date: str | None = None) -> list[str]:
    """
    Эвристически определяет список возможных проблем на поле на основе статистики.
    Учитывает сезон: зимой низкий NDVI/NDWI — норма.
    """
    problems = []
    if not statistics:
        return [] if _is_dormant_season(observation_date) else ["LOW_NDVI"]

    ndvi_stats = statistics.get('ndvi', {})
    ndwi_stats = statistics.get('ndwi', {})
    
    ndvi_mean = ndvi_stats.get('mean', 0)
    ndwi_mean = ndwi_stats.get('mean', 0)
    ndvi_std = ndvi_stats.get('std_dev', 0)

    if _is_dormant_season(observation_date):
        if ndvi_std > 0.15:
            problems.append("FIELD_VARIABILITY")
        return list(set(problems))

    if ndvi_mean < 0.45:
        problems.append("LOW_NDVI")
    if ndwi_mean < 0.1:
        problems.append("DROUGHT_STRESS")
    if ndwi_mean > 0.4 and ndvi_mean < 0.35:
        problems.append("WATERLOGGING")
    if ndvi_std > 0.15:
        problems.append("FIELD_VARIABILITY")

    problems.append("PEST_STRESS")
    problems.append("POTASSIUM_DEFICIENCY")
    
    if not problems:
        problems.append("LOW_NDVI")

    return list(set(problems))

@router.post("/fast/{field_id}", response_model=schemas.AnalysisRequestResponse, status_code=status.HTTP_202_ACCEPTED)
def start_fast_analysis(
    field_id: int,
    search_days: int = Query(14, ge=1, le=365), 
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Запускает быстрый анализ поля, создавая задачу в Celery.
    """
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    
    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to analyze this field")

    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="FAST"
    )
    
    try:
        geometry_dict = json.loads(field.geometry)
    except json.JSONDecodeError:
        crud.update_analysis_status(db, analysis_id=analysis_record.id, status="FAILED", result_data={"error": "Invalid geometry format"})
        raise HTTPException(status_code=500, detail="Could not parse field geometry.")

    celery_task = trigger_fast_analysis_task.delay(
        str(analysis_record.id),
        field.id,
        geometry_dict,
        search_days
    )
    
    crud.update_celery_task_id(db, analysis_id=analysis_record.id, celery_task_id=celery_task.id)

    return {"message": "Fast analysis started", "task_id": analysis_record.id}


@router.post("/detailed/{field_id}", response_model=schemas.AnalysisRequestResponse, status_code=status.HTTP_202_ACCEPTED)
def start_detailed_analysis(
    field_id: int,
    analysis_date: str | None = Query(None, description="Дата снимка в формате YYYY-MM-DD"),
    db: Session = Depends(get_db),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """
    Запускает детальный анализ поля, создавая задачу в Celery.
    Если указана analysis_date, воркер подберёт снимок ближе всего к этой дате.
    """
    field = crud.get_field_by_id(db, field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    if field.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to analyze this field")

    if analysis_date:
        try:
            datetime.strptime(analysis_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=422, detail="analysis_date должен быть в формате YYYY-MM-DD")

    analysis_record = crud.create_analysis_result(
        db=db, 
        field_id=field_id, 
        analysis_type="DETAILED"
    )

    try:
        geometry_dict = json.loads(field.geometry)
    except json.JSONDecodeError:
        crud.update_analysis_status(db, analysis_id=analysis_record.id, status="FAILED", result_data={"error": "Invalid geometry format"})
        raise HTTPException(status_code=500, detail="Could not parse field geometry.")

    celery_task = trigger_detailed_analysis_task.delay(
        str(analysis_record.id),
        field.id,
        geometry_dict,
        analysis_date
    )
    
    crud.update_celery_task_id(db, analysis_id=analysis_record.id, celery_task_id=celery_task.id)
    
    return {"message": "Detailed analysis started", "task_id": analysis_record.id}

@router.post("/callback", status_code=status.HTTP_200_OK)
async def analysis_callback(
    data: WorkerCallbackData,
    x_worker_token: str = Header(None),
    db: Session = Depends(get_db)
):
    """
    Этот эндпоинт принимает результаты от ML-воркера.
    """
    WORKER_SECRET = os.getenv("WORKER_SECRET_TOKEN")
    if not WORKER_SECRET or x_worker_token != WORKER_SECRET:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid worker token")

    analysis_record = crud.get_analysis_by_id(db, data.analysis_id)
    if not analysis_record:
        print(f"Callback received for unknown analysis_id: {data.analysis_id}")
        return {"message": "Callback received for unknown analysis."}

    if data.status == "FAILED":
        updated_analysis = crud.update_analysis_status(
            db, 
            analysis_id=data.analysis_id,
            status="FAILED",
            result_data=data.result_data
        )
        event_type = "fast_analysis_complete" if analysis_record.analysis_type == 'FAST' else "detailed_analysis_complete"
        websocket_message = {"event": event_type, "task_id": str(data.analysis_id), "field_id": analysis_record.field_id, "status": "FAILED", "result": data.result_data}
        await manager.send_personal_message(json.dumps(websocket_message), analysis_record.field.owner_id)
        return {"message": "Callback for FAILED task processed."}

    final_result_data = data.result_data or {}
    
    if analysis_record.analysis_type == 'DETAILED' and data.status == 'SUCCESS':
        print(f"[{data.analysis_id}] Received data from worker. Preparing for LLM.")
        
        field_info = analysis_record.field
        statistics = final_result_data.get("statistics", {})
        source_image = final_result_data.get("source_image") or {}
        observation_date = (source_image.get("datetime") or source_image.get("requested_date") or "")[:10] or None
        print(f"[{data.analysis_id}] Observation date: {observation_date}")

        if field_info and statistics:
            problem_types = determine_potential_problems(statistics, observation_date)
            print(f"[{data.analysis_id}] Heuristically determined problems: {problem_types}")

            relevant_products = []
            for problem in problem_types:
                products_for_problem = crud.get_products_by_problem_type(db, problem)
                relevant_products.extend(products_for_problem)
            
            unique_products = list({p.id: p for p in relevant_products}.values())
            print(f"[{data.analysis_id}] Found {len(unique_products)} unique products for LLM.")
            
            interpretation = await get_interpretation_from_llm(
                statistics=statistics,
                products=unique_products,
                field_area=field_info.area_hectares,
                crop_type=field_info.crop,
                observation_date=observation_date
            )
            
            final_result_data['interpretation'] = interpretation
            
            health_status = interpretation.get('health_status')
            if health_status:
                final_result_data['health_status'] = health_status
        else:
            final_result_data['interpretation'] = {
                "summary": "Ошибка: не удалось найти данные о поле или статистику для полного анализа.", 
                "detailed_recommendations": [], 
                "health_status": "NEEDS_ATTENTION"
            }
    
    updated_analysis = crud.update_analysis_status(
        db, 
        analysis_id=data.analysis_id,
        status=data.status,
        result_data=final_result_data
    )

    if not updated_analysis:
        return {"message": "Could not update analysis in DB."}
        
    owner_id = updated_analysis.field.owner_id
    event_type = "fast_analysis_complete" if updated_analysis.analysis_type == 'FAST' else "detailed_analysis_complete"
    
    websocket_message = {
        "event": event_type,
        "task_id": str(updated_analysis.id),
        "field_id": updated_analysis.field_id,
        "status": updated_analysis.status,
        "result": updated_analysis.result_data
    }
    await manager.send_personal_message(json.dumps(websocket_message), owner_id)

    return {"message": "Callback processed successfully."}


@router.post("/photo", status_code=status.HTTP_200_OK)
async def analyze_photo(
    file: UploadFile = File(...),
    crop: str | None = Form(None),
    note: str | None = Form(None),
    current_user: schemas.UserOut = Depends(get_current_user)
):
    """Анализ фотографии поля/растений мультимодальной LLM."""
    content_type = file.content_type or ""
    if not content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Загрузите файл изображения (JPEG, PNG, WebP)")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Пустой файл")
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Файл слишком большой (максимум 15 МБ)")
    data_url = f"data:{content_type};base64,{base64.b64encode(data).decode()}"
    report = await analyze_field_photo(data_url, crop=crop, note=note)
    return report
