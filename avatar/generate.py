"""Генерация видео-аватара через fal.ai Creatify Aurora."""

import fal_client
from config import FAL_KEY, AVATAR_MODEL, AVATAR_IMAGE_URL, USE_MOCKS, MOCK_AVATAR

import os
os.environ["FAL_KEY"] = FAL_KEY

# Мок-URL для отладки (не вызывает платное API)
MOCK_VIDEO_URL = "https://fal.media/files/mock/mock_avatar_video.mp4"

AVATAR_PROMPT = (
    "4K studio interview, medium close-up. "
    "Soft key-light, light-grey backdrop. "
    "Presenter faces lens, steady eye-contact. Ultra-sharp."
)


def generate_video(audio_url: str, resolution: str = "480p") -> str:
    """
    Генерация видео-аватара через fal.ai Creatify Aurora.

    Args:
        audio_url: URL аудиофайла (из TTS)
        resolution: Разрешение видео ("480p" для отладки, "720p" для финала)

    Returns:
        URL видеофайла
    """
    if USE_MOCKS and MOCK_AVATAR:
        print(f"  [Avatar mock] audio: {audio_url[:60]}...")
        return MOCK_VIDEO_URL

    result = fal_client.subscribe(AVATAR_MODEL, arguments={
        "image_url": AVATAR_IMAGE_URL,
        "audio_url": audio_url,
        "prompt": AVATAR_PROMPT,
        "guidance_scale": 1,
        "audio_guidance_scale": 2,
        "resolution": resolution,
    })
    return result["video"]["url"]
