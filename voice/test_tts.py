"""Тест Voice Clone + TTS: клонирование голоса и генерация речи."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fal_client
from config import FAL_KEY, VOICE_ID, TTS_MODEL
os.environ["FAL_KEY"] = FAL_KEY


def test_clone():
    """Загрузить сэмпл и клонировать голос."""
    sample_path = "voice/my_voice_sample.m4a"
    if not os.path.exists(sample_path):
        print(f"Файл {sample_path} не найден")
        return

    print(f"1. Загружаю сэмпл: {sample_path}")
    url = fal_client.upload_file(sample_path)
    print(f"   URL: {url}")

    print("2. Клонирую голос...")
    from voice.clone import clone_voice
    vid = clone_voice(url)
    print(f"   voice_id: {vid}")
    print(f"   Добавь в .env: VOICE_ID={vid}")
    return vid


def test_tts(voice_id: str = None):
    """Генерация речи клонированным голосом."""
    vid = voice_id or VOICE_ID
    if not vid:
        print("VOICE_ID не задан в .env")
        return

    print(f"3. Генерация речи (custom_voice_id={vid[:20]}...)")
    result = fal_client.subscribe(TTS_MODEL, arguments={
        "text": "Рекомендую ресторан Бочка в центре Алматы. Отличная кухня и уютная атмосфера.",
        "voice_setting": {
            "voice_id": vid,
            "speed": 1,
            "vol": 1,
        },
        "language": "Russian",
    })
    audio_url = result["audio"]["url"]
    print(f"   Audio URL: {audio_url}")
    print("   Открой ссылку в браузере и проверь голос.")


if __name__ == "__main__":
    if "--clone" in sys.argv:
        vid = test_clone()
        if vid:
            test_tts(vid)
    else:
        test_tts()
