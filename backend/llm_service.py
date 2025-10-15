# backend/llm_service.py

import os
import json
from groq import AsyncGroq

# Загружаем ключ API из переменных окружения
API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise ValueError("GROQ_API_KEY is not set in environment variables.")

# Инициализируем асинхронный клиент Groq
client = AsyncGroq(api_key=API_KEY)

def build_prompt(statistics: dict) -> str:
    """Создает системный промпт для LLM на основе данных анализа."""
    
    prompt_parts = [
        "ТЫ — ИИ-ассистент для агронома. Твоя задача — проанализировать данные со спутникового снимка и предоставить краткие, четкие выводы и практические рекомендации.",
        "Всегда отвечай в формате JSON.",
        "Вот данные анализа поля в формате JSON:",
        f"```json\n{json.dumps(statistics, indent=2)}\n```",
        "Твой ответ ДОЛЖЕН быть JSON-объектом со следующей структурой:",
        '{ "summary": "Краткий вывод о состоянии поля на 1-2 предложения.", "recommendations": ["Список из 2-3 практических рекомендаций в виде строк."] }',
        "Не добавляй никаких других пояснений или текста до или после JSON-объекта."
    ]
    return "\n".join(prompt_parts)

async def get_interpretation_from_llm(statistics: dict) -> dict:
    """
    Отправляет данные в Groq API и возвращает структурированный ответ.
    """
    if not statistics:
        return {
            "summary": "Недостаточно данных для анализа.",
            "recommendations": ["Проведите повторный анализ поля."]
        }
        
    prompt = build_prompt(statistics)
    
    try:
        chat_completion = await client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            # --- ИЗМЕНЕНИЕ ЗДЕСЬ ---
            model="llama-3.1-8b-instant",  # Используем актуальную и быструю модель
            temperature=0.4,
            max_tokens=1024,
            top_p=1,
            response_format={"type": "json_object"}, # Принудительный JSON-ответ
        )
        
        response_content = chat_completion.choices[0].message.content
        interpretation = json.loads(response_content)
        
        # Простая валидация
        if "summary" in interpretation and "recommendations" in interpretation:
            return interpretation
        else:
            raise ValueError("LLM returned incomplete JSON structure.")

    except Exception as e:
        print(f"Error calling Groq API or parsing response: {e}")
        # Возвращаем дефолтный ответ в случае любой ошибки
        return {
            "summary": "Не удалось получить интерпретацию от ИИ-ассистента.",
            "recommendations": ["Проверьте статистику вручную и попробуйте провести анализ позже."]
        }