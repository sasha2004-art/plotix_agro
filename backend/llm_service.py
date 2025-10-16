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

def build_prompt(statistics: dict) -> str:
    """Создает системный промпт для LLM на основе данных анализа."""
    
    prompt_parts = [
        "ТЫ — ИИ-ассистент для агронома. Твоя задача — проанализировать данные со спутникового снимка и предоставить краткие, четкие выводы и практические рекомендации.",
        "Всегда отвечай в формате JSON строго без дополнительных комментариев.",
        "Вот данные анализа поля в формате JSON:",
        f"```json\n{json.dumps(statistics, indent=2)}\n```",
        "Твой ответ ДОЛЖЕН быть JSON-объектом со следующей структурой:",
        '{\n  "summary": "Краткий вывод о состоянии поля на 1-2 предложения, основанный на всех индексах.",\n  "recommendations": ["Список из 2-3 практических рекомендаций в виде строк."],\n  "health_status": "Выбери строго одно из значений: GOOD, NEEDS_ATTENTION или POOR."\n}',
        "health_status обязан отражать общий вывод по данным. Не добавляй никаких других пояснений или текста до или после JSON-объекта."
    ]
    return "\n".join(prompt_parts)

@retry(
    # Pillar 1: Делаем не более 3 попыток (1 первая + 2 повторных)
    stop=stop_after_attempt(3), 
    
    # Pillar 2 & 3: Настраиваем "умное ожидание"
    # Сначала ждем экспоненциально (1с*2^0=1с, 1с*2^1=2с, ...), но не меньше 1с и не больше 10с
    # А затем добавляем "дрожание" - случайную задержку от 0 до 2 секунд.
    wait=wait_exponential(multiplier=1, min=1, max=10) + wait_random(0, 2)
)
async def _call_groq_api_with_retry(prompt: str) -> dict:
    """
    Внутренняя, "обернутая" в логику повторов функция.
    Она будет автоматически перезапускаться декоратором @retry в случае ошибки.
    """
    print("Attempting to call Groq API...")
    try:
        chat_completion = await client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            temperature=0.4,
            max_tokens=1024,
            top_p=1,
            response_format={"type": "json_object"},
        )
        response_content = chat_completion.choices[0].message.content
        interpretation = json.loads(response_content)
        
        # Простая валидация ответа
        if (
            "summary" in interpretation
            and "recommendations" in interpretation
            and "health_status" in interpretation
            and interpretation["health_status"] in {"GOOD", "NEEDS_ATTENTION", "POOR"}
        ):
            print("Groq API call successful with valid structure.")
            return interpretation
        else:
            # Если Groq вернул не то, что мы ждали, это тоже ошибка, нужно повторить
            print("LLM returned incomplete JSON. Forcing a retry...")
            raise ValueError("Incomplete JSON structure from LLM.")

    except Exception as e:
        # Если произошла любая ошибка (сетевая, 500 от сервера, и т.д.)
        # мы просто выводим сообщение и "перевыбрасываем" исключение.
        # Tenacity поймает его и решит, нужно ли делать еще одну попытку.
        print(f"An error occurred: {e}. Tenacity will handle the retry if attempts are left.")
        raise e

async def get_interpretation_from_llm(statistics: dict) -> dict:
    """
    Основная функция, которую вызывает остальной код.
    Она скрывает в себе всю сложность повторных попыток.
    """
    if not statistics:
        return {
            "summary": "Недостаточно данных для анализа.",
            "recommendations": ["Проведите повторный анализ поля."]
        }
        
    prompt = build_prompt(statistics)
    
    try:
        # Мы вызываем нашу "умную" функцию.
        # Если она успешно вернет результат (даже со второй или третьей попытки),
        # мы просто получим его здесь.
        return await _call_groq_api_with_retry(prompt)
    except Exception as e:
        # Этот блок `except` сработает только в одном случае:
        # если ВСЕ попытки, определенные в @retry (в нашем случае 3), провалились.
        # Это наша последняя линия обороны.
        print(f"Failed to get interpretation from LLM after all retries. Error: {e}")
        # Возвращаем пользователю осмысленное сообщение об ошибке
        return {
            "summary": "Не удалось получить интерпретацию от ИИ-ассистента. Сервис временно недоступен.",
            "recommendations": ["Статистика рассчитана, но рекомендации от ИИ получить не удалось. Пожалуйста, попробуйте провести анализ позже."]
        }