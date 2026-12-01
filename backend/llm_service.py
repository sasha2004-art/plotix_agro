# backend/llm_service.py

import os
import json
from datetime import datetime, timezone
from groq import AsyncGroq
from tenacity import retry, stop_after_attempt, wait_exponential, wait_random

MODEL = "qwen/qwen3.8-27b"

# Загружаем ключ API из переменных окружения
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise ValueError("GROQ_API_KEY is not set in environment variables.")

# Инициализируем асинхронный клиент Groq
client = AsyncGroq(api_key=API_KEY)


def _month_from_date(date_str):
    if date_str:
        try:
            return int(str(date_str)[5:7])
        except (ValueError, TypeError, IndexError):
            pass
    return datetime.now(timezone.utc).month


def _season_info(date_str):
    month = _month_from_date(date_str)
    if month in (12, 1, 2):
        return month, "зима", True
    if month in (3, 4, 5):
        return month, "весна", False
    if month in (6, 7, 8):
        return month, "лето", False
    return month, "осень", False


def build_prompt(statistics: dict, products: list, field_area: float, crop_type: str, observation_date: str | None = None) -> str:
    """Создает системный промпт для LLM на основе всех данных."""

    products_json_list = [p.to_dict() for p in products] if products else []
    products_str = json.dumps(products_json_list, indent=2, ensure_ascii=False)

    month, season, is_winter = _season_info(observation_date)
    date_line = (
        f"Дата спутникового снимка: {observation_date or 'не указана'} "
        f"(месяц {month}, сезон: {season})."
    )
    if is_winter or month == 11:
        season_rule = (
            "ВАЖНО: это поздняя осень/зима. Низкие значения NDVI и NDWI в этот период естественны "
            "из-за снега, низкого солнца и состояния покоя растений. Не ставь статус POOR и не назначай "
            "срочные подкормки только из-за низкого NDVI. Если нет явных признаков эрозии, болезней или "
            "сильной неоднородности, ставь GOOD и пиши, что с полем всё в порядке, а рекомендации — "
            "плановые/весенние. Если данные выглядят нормально для сезона, массив detailed_recommendations "
            "может быть пустым."
        )
    else:
        season_rule = (
            "Учитывай сезон и дату съёмки: для весны/лета/осени оценивай NDVI относительно фенофазы культуры "
            "и не делай выводов, не соответствующих сезону."
        )

    prompt_parts = [
        "ТЫ — ИИ-ассистент, агроном-экономист. Твоя задача — проанализировать спутниковые данные поля, поставить диагноз и предложить экономически обоснованный план действий.",
        "Всегда отвечай в формате JSON строго без дополнительных комментариев или текста до/после JSON.",
        date_line,
        season_rule,
        "Вот данные анализа поля:",
        f"```json\n{json.dumps(statistics, indent=2, ensure_ascii=False)}\n```",
        f"Дополнительная информация: Площадь поля: {field_area:.2f} га. Выращиваемая культура: {crop_type}.",
        "\nНиже приведен список доступных агрохимических решений и услуг. Твоя задача — выбрать из них наиболее подходящие.",
        f"```json\n{products_str}\n```",
        "\nТвои ЗАДАЧИ:",
        "1. **Общий вывод (summary):** Напиши краткий вывод о состоянии поля (1-2 предложения), основываясь на всех индексах (NDVI, NDWI, и т.д.), их однородности (std_dev), сезоне и дате снимка.",
        "2. **Статус (health_status):** Присвой полю один из статусов: 'GOOD', 'NEEDS_ATTENTION' или 'POOR'. Зимой при естественно низком NDVI ставь 'GOOD'.",
        "3. **Детальные рекомендации (detailed_recommendations):** Выбери 1 или 2 НАИБОЛЕЕ подходящих решения из предоставленного списка. Если ни одно не подходит (например, зимой), оставь массив пустым. Для каждого выбранного решения:",
        "   - `product_name`: Название продукта/услуги.",
        "   - `application_method`: Технология применения (возьми из описания).",
        "   - `estimated_cost`: Рассчитай ОБЩУЮ примерную стоимость, умножив `avg_cost_per_hectare` на площадь поля. Результат должен быть числом.",
        "   - `rationale`: Напиши краткое, но убедительное обоснование, почему именно это решение подходит в данном случае, ссылаясь на данные из статистики и сезон.",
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
    """Внутренняя, "обернутая" в логику повторов функция."""
    print("Attempting to call Groq API...")
    try:
        chat_completion = await client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL,
            temperature=0.4,
            max_tokens=800,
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


def _fallback_interpretation(statistics: dict, products: list, field_area: float, crop_type: str, observation_date: str | None = None) -> dict:
    """Локальная эвристика на случай недоступности LLM (демо-режим)."""
    ndvi = statistics.get("ndvi", {})
    ndwi = statistics.get("ndwi", {})
    ndvi_mean = ndvi.get("mean", 0.0)
    ndvi_std = ndvi.get("std_dev", 0.0)
    ndwi_mean = ndwi.get("mean", 0.0)
    month, season, _ = _season_info(observation_date)

    if month == 11 or month in (12, 1, 2, 3):
        health = "GOOD" if ndvi_std < 0.15 else "NEEDS_ATTENTION"
        summary = (
            f"Снимок от {observation_date or 'текущей даты'}: поздняя осень/зима. "
            f"Низкие NDVI ({ndvi_mean:.2f}) и NDWI ({ndwi_mean:.2f}) естественны для этого сезона "
            f"(снег/покой растений). С полем всё в порядке, рекомендуется плановое наблюдение весной."
        )
        recs = []
        if health == "NEEDS_ATTENTION" and products:
            p = products[0]
            recs.append({
                "product_name": getattr(p, "name", "Агрорешение"),
                "application_method": getattr(p, "application_method", ""),
                "estimated_cost": round((getattr(p, "avg_cost_per_hectare", 0) or 0) * field_area, 2),
                "rationale": "Плановая мера на весну с учётом выявленной неоднородности поля.",
            })
        return {"summary": summary, "health_status": health, "detailed_recommendations": recs}

    if ndvi_mean >= 0.55 and ndvi_std < 0.15:
        health = "GOOD"
        summary = (f"Поле в хорошем состоянии: средний NDVI {ndvi_mean:.2f}, "
                   f"вегетация развита равномерно. Рекомендуется плановое наблюдение.")
    elif ndvi_mean >= 0.4:
        health = "NEEDS_ATTENTION"
        summary = (f"Средний NDVI {ndvi_mean:.2f} — вегетация умеренная. "
                   f"Есть признаки неоднородности (σ={ndvi_std:.2f}), требуется корректировка ухода.")
    else:
        health = "POOR"
        summary = (f"Средний NDVI {ndvi_mean:.2f} — низкая вегетация. "
                   f"Рекомендуется срочная диагностика и внесение удобрений.")

    if ndwi_mean < 0.1:
        summary += " Влагообеспеченность низкая (NDWI ниже нормы)."

    recs = []
    for p in products[:2]:
        cost_per_ha = getattr(p, "avg_cost_per_hectare", 0) or 0
        recs.append({
            "product_name": getattr(p, "name", "Агрорешение"),
            "application_method": getattr(p, "application_method", ""),
            "estimated_cost": round(cost_per_ha * field_area, 2),
            "rationale": (f"Подходит для культуры «{crop_type}» при NDVI {ndvi_mean:.2f} "
                          f"и NDWI {ndwi_mean:.2f}; внесение на площади {field_area:.1f} га."),
        })

    return {"summary": summary, "health_status": health, "detailed_recommendations": recs}


async def get_interpretation_from_llm(statistics: dict, products: list, field_area: float, crop_type: str, observation_date: str | None = None) -> dict:
    """Основная функция, которую вызывает остальной код."""
    if not statistics:
        return {
            "summary": "Недостаточно данных для анализа.",
            "health_status": "NEEDS_ATTENTION",
            "detailed_recommendations": []
        }

    prompt = build_prompt(statistics, products, field_area, crop_type, observation_date)

    try:
        return await _call_groq_api_with_retry(prompt)
    except Exception as e:
        print(f"Failed to get interpretation from LLM after all retries. Error: {e}")
        return _fallback_interpretation(statistics, products, field_area, crop_type, observation_date)


async def analyze_field_photo(image_data_url: str, crop: str | None = None, note: str | None = None) -> dict:
    """Анализ фотографии поля/растений мультимодальной моделью Groq."""
    prompt = (
        "Ты — опытный агроном-эксперт. Проанализируй приложенную фотографию поля, посевов или растений. "
        "Оцени состояние растений, признаки болезней/вредителей, дефицита питательных веществ, "
        "сорняков, засухи/переувлажнения, эрозии почвы и общее качество посева. "
        "Если на фото зима или снег — учитывай сезон и не считай отсутствие зелени проблемой. "
        f"Культура (если указана): {crop or 'не указана'}. Комментарий пользователя: {note or 'нет'}.\n"
        "Всегда отвечай строго JSON-объектом без пояснений вокруг, на русском языке, структуры:\n"
        '{\n'
        '  "summary": "Краткий вывод о состоянии поля/растений (2-4 предложения)",\n'
        '  "health_status": "GOOD" | "NEEDS_ATTENTION" | "POOR",\n'
        '  "detected_issues": ["список выявленных проблем или наблюдений, может быть пустым"],\n'
        '  "recommendations": ["конкретные рекомендации по уходу, 2-5 пунктов"],\n'
        '  "confidence": "высокая" | "средняя" | "низкая"\n'
        '}'
    )
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_data_url}},
            ],
        }
    ]

    last_error = None
    for attempt in range(1, 3):
        try:
            print(f"Attempting photo analysis via Groq API (attempt {attempt})...")
            chat_completion = await client.chat.completions.create(
                messages=messages,
                model=MODEL,
                temperature=0.4,
                max_tokens=800,
                top_p=1,
                response_format={"type": "json_object"},
            )
            content = chat_completion.choices[0].message.content
            report = json.loads(content)
            if report.get("health_status") not in {"GOOD", "NEEDS_ATTENTION", "POOR"}:
                report["health_status"] = "NEEDS_ATTENTION"
            if not isinstance(report.get("detected_issues"), list):
                report["detected_issues"] = []
            if not isinstance(report.get("recommendations"), list):
                report["recommendations"] = []
            if not report.get("summary"):
                report["summary"] = "Анализ выполнен, но модель не вернула текстовое заключение."
            report.setdefault("confidence", "средняя")
            print("Photo analysis via Groq API successful.")
            return report
        except Exception as e:
            last_error = e
            print(f"Photo analysis attempt {attempt} failed: {e}")

    return {
        "summary": "Не удалось получить заключение по фотографии: сервис ИИ временно недоступен. Попробуйте повторить анализ чуть позже.",
        "health_status": "NEEDS_ATTENTION",
        "detected_issues": [],
        "recommendations": ["Повторите загрузку фото через минуту."],
        "confidence": "низкая",
        "error": str(last_error) if last_error else None,
    }
