"""Custom Skill: ресторанный критик — анализ фото ресторана через GPT-4o vision."""

import json
from openai import AsyncOpenAI
from config import OPENAI_API_KEY, LLM_MODEL_VISION

openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY)

CRITIC_PROMPT = (
    "Ты — ресторанный критик. По фото ресторана (интерьер, вывеска, зал) определи:\n"
    "1. level: уровень заведения (fastfood / casual / mid-range / fine_dining)\n"
    "2. status: тип (семейный / романтический / бизнес-ланч / молодёжный / банкетный)\n"
    "3. description: краткая характеристика атмосферы и целевой аудитории (1-2 предложения)\n"
    "4. confidence: уверенность от 0.0 до 1.0\n\n"
    "Ответь ТОЛЬКО валидным JSON без markdown."
)


async def analyze_restaurant_photo(image_url: str) -> dict:
    """
    Анализ фото ресторана через GPT-4o-mini vision.

    Args:
        image_url: URL изображения или base64 data URL

    Returns:
        dict с ключами: level, status, description, confidence
    """
    try:
        response = await openai_client.chat.completions.create(
            model=LLM_MODEL_VISION,
            messages=[
                {"role": "system", "content": CRITIC_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Оцени этот ресторан по фото."},
                        {"type": "image_url", "image_url": {"url": image_url, "detail": "low"}},
                    ],
                },
            ],
            max_tokens=200,
        )

        text = response.choices[0].message.content or ""
        # Убираем возможные markdown-обёртки
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(text)

    except json.JSONDecodeError:
        return {"level": "unknown", "status": "unknown", "description": text, "confidence": 0.0}
    except Exception as e:
        return {"level": "unknown", "status": "unknown", "description": f"Ошибка анализа: {e}", "confidence": 0.0}
