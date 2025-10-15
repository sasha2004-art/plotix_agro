# backend/llm_service.py

import os
import json
import google.generativeai as genai

# Загружаем ключ API из переменных окружения
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not set in environment variables.")

genai.configure(api_key=API_KEY)

# Настраиваем модель
generation_config = {
    "temperature": 0.4,
    "top_p": 1,
    "top_k": 32,
    "max_output_tokens": 4096,
}
safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash-latest",
    generation_config=generation_config,
    safety_settings=safety_settings
)

def build_prompt(statistics: dict) -> str:
    """Создает текстовый промпт для LLM на основе данных анализа."""
    
    prompt_parts = [
        "ТЫ — ИИ-ассистент для агронома. Твоя задача — проанализировать данные со спутникового снимка и предоставить краткие, четкие выводы и практические рекомендации. Ответ ДОЛЖЕН БЫТЬ в формате JSON.",
        "Вот данные анализа поля в формате JSON:",
        f"```json\n{json.dumps(statistics, indent=2)}\n```",
        "Твой ответ ДОЛЖЕН быть JSON-объектом со следующей структурой:",
        '{ "summary": "Краткий вывод о состоянии поля на 1-2 предложения.", "recommendations": ["Список из 2-3 практических рекомендаций в виде строк."] }',
        "Не добавляй никаких других пояснений или текста до или после JSON-объекта."
    ]
    return "\n".join(prompt_parts)

async def get_interpretation_from_llm(statistics: dict) -> dict:
    """
    Отправляет данные в Gemini API и возвращает структурированный ответ.
    """
    if not statistics:
        return {
            "summary": "Недостаточно данных для анализа.",
            "recommendations": ["Проведите повторный анализ поля."]
        }
        
    prompt = build_prompt(statistics)
    
    try:
        # Используем асинхронный вызов
        response = await model.generate_content_async(prompt)
        
        # Очищаем ответ от возможных "артефактов"
        cleaned_response = response.text.strip().replace("```json", "").replace("```", "")
        
        # Парсим JSON
        interpretation = json.loads(cleaned_response)
        
        # Простая валидация
        if "summary" in interpretation and "recommendations" in interpretation:
            return interpretation
        else:
            raise ValueError("LLM returned incomplete JSON structure.")

    except Exception as e:
        print(f"Error calling LLM or parsing response: {e}")
        # Возвращаем дефолтный ответ в случае любой ошибки
        return {
            "summary": "Не удалось получить интерпретацию от ИИ-ассистента.",
            "recommendations": ["Проверьте статистику вручную и попробуйте провести анализ позже."]
        }