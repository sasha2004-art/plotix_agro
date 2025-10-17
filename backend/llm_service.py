# backend/llm_service.py

import os
import json
import random
from groq import AsyncGroq
from tenacity import retry, stop_after_attempt, wait_exponential, wait_random 

# Загружаем ключ API из переменных окружения
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise ValueError("GROQ_API_KEY is not set in environment variables.")

# Инициализируем асинхронный клиент Groq
client = AsyncGroq(api_key=API_KEY)

def build_prompt(statistics: dict, products: list, field_area: float, crop_type: str) -> str:
    """Создает системный промпт для LLM на основе всех данных."""
    
    products_json_list = [p.to_dict() for p in products] if products else []
    products_str = json.dumps(products_json_list, indent=2, ensure_ascii=False)

    prompt_parts = [
        "ТЫ — ИИ-ассистент, агроном-экономист. Твоя задача — проанализировать спутниковые данные поля, поставить диагноз и предложить экономически обоснованный план действий.",
        "Всегда отвечай в формате JSON строго без дополнительных комментариев или текста до/после JSON.",
        "Вот данные анализа поля:",
        f"```json\n{json.dumps(statistics, indent=2, ensure_ascii=False)}\n```",
        f"Дополнительная информация: Площадь поля: {field_area:.2f} га. Выращиваемая культура: {crop_type}.",
        "\nНиже приведен список доступных агрохимических решений и услуг. Твоя задача — выбрать из них наиболее подходящие.",
        f"```json\n{products_str}\n```",
        "\nТвои ЗАДАЧИ:",
        "1. **Общий вывод (summary):** Напиши краткий вывод о состоянии поля (1-2 предложения), основываясь на всех индексах (NDVI, NDWI, и т.д.) и их однородности (std_dev).",
        "2. **Статус (health_status):** Присвой полю один из статусов: 'GOOD', 'NEEDS_ATTENTION' или 'POOR'.",
        "3. **Детальные рекомендации (detailed_recommendations):** Выбери 1 или 2 НАИБОЛЕЕ подходящих решения из предоставленного списка. Если ни одно не подходит, оставь массив пустым. Для каждого выбранного решения:",
        "   - `product_name`: Название продукта/услуги.",
        "   - `application_method`: Технология применения (возьми из описания).",
        "   - `estimated_cost`: Рассчитай ОБЩУЮ примерную стоимость, умножив `avg_cost_per_hectare` на площадь поля. Результат должен быть числом.",
        "   - `rationale`: Напиши краткое, но убедительное обоснование, почему именно это решение подходит в данном случае, ссылаясь на данные из статистики.",
        "\nТвой ответ ДОЛЖЕН быть JSON-объектом СТРОГО со следующей структурой:",
        '{\n'
        '  "summary": "Краткий вывод о состоянии поля...",\n'
        '  "health_status": "NEEDS_ATTENTION",\n'
        '  "detailed_recommendations": [\n'
        '    {\n'
        '      "product_name": "Название продукта 1",\n'
        '      "application_method": "Описание технологии...",\n'
        '      "estimated_cost": 12345.67,\n'
        '      "rationale": "Обоснование выбора..."\n'
        '    }\n'
        '  ]\n'
        '}'
    ]
    return "\n".join(prompt_parts)

@retry(
    stop=stop_after_attempt(3), 
    wait=wait_exponential(multiplier=1, min=1, max=10) + wait_random(0, 2)
)
async def _call_groq_api_with_retry(prompt: str) -> dict:
    """
    Внутренняя, "обернутая" в логику повторов функция.
    """
    print("Attempting to call Groq API...")
    try:
        chat_completion = await client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.4,
            max_tokens=2048,
            top_p=1,
            response_format={"type": "json_object"},
        )
        response_content = chat_completion.choices[0].message.content
        interpretation = json.loads(response_content)
        
        if (
            "summary" in interpretation
            and "health_status" in interpretation
            and "detailed_recommendations" in interpretation
            and isinstance(interpretation["detailed_recommendations"], list)
            and interpretation["health_status"] in {"GOOD", "NEEDS_ATTENTION", "POOR"}
        ):
            print("Groq API call successful with valid new structure.")
            return interpretation
        else:
            print("LLM returned incomplete JSON for detailed recommendations. Forcing a retry...")
            raise ValueError("Incomplete detailed JSON structure from LLM.")

    except Exception as e:
        print(f"An error occurred: {e}. Tenacity will handle the retry if attempts are left.")
        raise e

async def get_interpretation_from_llm(statistics: dict, products: list, field_area: float, crop_type: str) -> dict:
    """
    Основная функция, которую вызывает остальной код.
    """
    if not statistics:
        return {
            "summary": "Недостаточно данных для анализа.",
            "health_status": "NEEDS_ATTENTION",
            "detailed_recommendations": []
        }
        
    prompt = build_prompt(statistics, products, field_area, crop_type)
    
    try:
        return await _call_groq_api_with_retry(prompt)
    except Exception as e:
        print(f"Failed to get interpretation from LLM after all retries. Error: {e}")
        return {
            "summary": "Не удалось получить интерпретацию от ИИ-ассистента. Сервис временно недоступен.",
            "health_status": "NEEDS_ATTENTION",
            "detailed_recommendations": []
        }