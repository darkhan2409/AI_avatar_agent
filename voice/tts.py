"""TTS — генерация речи через fal.ai MiniMax Speech-02-Turbo."""

import fal_client
from config import FAL_KEY, VOICE_ID, TTS_MODEL, USE_MOCKS, MOCK_TTS

import os
os.environ["FAL_KEY"] = FAL_KEY

# Мок-URL для отладки (не вызывает платное API)
MOCK_AUDIO_URL = "https://fal.media/files/mock/mock_tts_audio.mp3"


def generate_speech(text: str) -> str:
    """
    Генерация речи клонированным голосом через fal.ai MiniMax.

    Args:
        text: Текст для озвучки (рекомендуется до 300 символов)

    Returns:
        URL аудиофайла
    """
    if USE_MOCKS and MOCK_TTS:
        print(f"  [TTS mock] текст: {text[:80]}...")
        return MOCK_AUDIO_URL

    result = fal_client.subscribe(TTS_MODEL, arguments={
        "text": text,
        "voice_setting": {
            "voice_id": VOICE_ID,
            "speed": 1,
            "vol": 1,
        },
        "language": "Russian",
    })
    return result["audio"]["url"]
