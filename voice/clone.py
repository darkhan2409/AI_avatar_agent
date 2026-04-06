"""Клонирование голоса через fal.ai MiniMax Voice Clone."""

import fal_client
from config import FAL_KEY

import os
os.environ["FAL_KEY"] = FAL_KEY


def clone_voice(audio_url: str, preview_text: str = "Привет! Это тест клонированного голоса.") -> str:
    """
    Клонирование голоса через fal.ai MiniMax.

    Args:
        audio_url: URL аудиосэмпла голоса (минимум 10 сек, чистый звук)
        preview_text: Текст для превью клонированного голоса

    Returns:
        voice_id для использования в TTS
    """
    result = fal_client.subscribe("fal-ai/minimax/voice-clone", arguments={
        "audio_url": audio_url,
        "preview_text": preview_text,
        "language": "Russian",
    })
    return result["custom_voice_id"]


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Использование: python voice/clone.py <audio_url>")
        print("Пример: python voice/clone.py https://example.com/my_voice.wav")
        sys.exit(1)

    url = sys.argv[1]
    print(f"Клонирование голоса из: {url}")
    vid = clone_voice(url)
    print(f"voice_id: {vid}")
    print(f"Добавь в .env: VOICE_ID={vid}")
