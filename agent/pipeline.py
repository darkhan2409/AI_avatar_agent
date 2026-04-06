"""Pipeline — оркестратор: ASR → LLM → TTS → Avatar."""

import asyncio
import base64
from voice.asr import transcribe
from agent.llm import agent_chat
from voice.tts import generate_speech
from avatar.generate import generate_video


async def run_pipeline(
    text: str = None,
    audio_path: str = None,
    image_path: str = None,
    history: list = None,
) -> dict:
    """
    Полный pipeline: вход (текст/аудио/фото) → ответ (текст + аудио + видео).

    Args:
        text: Текстовый запрос
        audio_path: Путь к аудиофайлу (голосовой ввод)
        image_path: Путь к изображению
        history: История диалога

    Returns:
        {"text": str, "audio_url": str|None, "video_url": str|None}
    """
    # 1. ASR: аудио → текст
    if audio_path and not text:
        try:
            text = await asyncio.to_thread(transcribe, audio_path)
            print(f"  [ASR] {text}")
        except Exception as e:
            print(f"  [ASR error] {e}")
            return {"text": "Не удалось распознать речь. Попробуйте ещё раз.", "audio_url": None, "video_url": None}

    # Фото без текста → ресторанный критик
    if not text and image_path:
        text = "Оцени этот ресторан по фото."

    if not text:
        return {"text": "Пустой запрос.", "audio_url": None, "video_url": None}

    # 2. Image → base64
    image_data = None
    if image_path:
        try:
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()
        except Exception as e:
            print(f"  [Image error] {e}")

    # 3. LLM + MCP tools → текстовый ответ
    try:
        response_text = await agent_chat(text, image_data=image_data, history=history)
        print(f"  [LLM] {response_text[:100]}...")
    except Exception as e:
        print(f"  [LLM error] {e}")
        return {"text": "Ошибка при обработке запроса.", "audio_url": None, "video_url": None}

    # 4. Обрезка длинного текста (≤500 символов — экономия TTS/Avatar)
    if len(response_text) > 500:
        response_text = response_text[:497] + "..."

    # 5. TTS → audio_url (если упал — возвращаем text без аудио)
    audio_url = None
    try:
        audio_url = await asyncio.to_thread(generate_speech, response_text)
        print(f"  [TTS] {audio_url}")
    except Exception as e:
        print(f"  [TTS error] {e}")

    # 6. Avatar → video_url (если упал — text + audio без видео)
    video_url = None
    if audio_url:
        try:
            video_url = await asyncio.to_thread(generate_video, audio_url)
            print(f"  [Avatar] {video_url}")
        except Exception as e:
            print(f"  [Avatar error] {e}")

    return {"text": response_text, "audio_url": audio_url, "video_url": video_url}
