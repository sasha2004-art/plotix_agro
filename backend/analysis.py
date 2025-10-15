# backend/analysis.py

import os
import json
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Header, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

import crud
import schemas
from database import SessionLocal
from auth import get_current_user
from tasks import trigger_fast_analysis_task, trigger_detailed_analysis_task
from websocket_manager import manager
from llm_service import get_interpretation_from_llm  # <-- НОВЫЙ ИМПОРТ

# ... остальная часть файла до эндпоинта /callback без изменений ...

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

    # Получаем запись анализа из БД
    analysis_record = crud.get_analysis_by_id(db, data.analysis_id) # Предполагается, что такая функция есть в crud
    if not analysis_record:
        print(f"Callback received for unknown analysis_id: {data.analysis_id}")
        return {"message": "Callback received for unknown analysis."}

    # Если воркер вернул ошибку, просто сохраняем ее и уведомляем пользователя
    if data.status == "FAILED":
        updated_analysis = crud.update_analysis_status(
            db, 
            analysis_id=data.analysis_id,
            status="FAILED",
            result_data=data.result_data
        )
        # Отправляем сообщение об ошибке
        event_type = "detailed_analysis_complete" # или fast
        websocket_message = {"event": event_type, "task_id": str(data.analysis_id), "field_id": analysis_record.field_id, "status": "FAILED", "result": data.result_data}
        await manager.send_personal_message(json.dumps(websocket_message), analysis_record.field.owner_id)
        return {"message": "Callback for FAILED task processed."}

    # --- НОВАЯ ЛОГИКА ДЛЯ ДЕТАЛЬНОГО АНАЛИЗА ---
    if analysis_record.analysis_type == 'DETAILED' and data.status == 'SUCCESS':
        print(f"[{data.analysis_id}] Received data from worker. Calling LLM for interpretation...")
        
        # 1. Асинхронно вызываем LLM
        interpretation = await get_interpretation_from_llm(data.result_data.get("statistics", {}))
        
        # 2. Дополняем результат данными от LLM
        final_result_data = data.result_data
        final_result_data['interpretation'] = interpretation
        
        # 3. Сохраняем ПОЛНЫЙ результат в БД
        updated_analysis = crud.update_analysis_status(
            db, 
            analysis_id=data.analysis_id,
            status="SUCCESS",
            result_data=final_result_data
        )
    else:
        # Для FAST анализа или других случаев оставляем старую логику
        updated_analysis = crud.update_analysis_status(
            db, 
            analysis_id=data.analysis_id,
            status=data.status,
            result_data=data.result_data
        )

    if not updated_analysis:
        return {"message": "Could not update analysis in DB."}
        
    # 4. Отправляем уведомление пользователю через WebSocket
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