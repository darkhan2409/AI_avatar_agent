"""ASR — распознавание речи через OpenAI Whisper."""

from openai import OpenAI
from config import OPENAI_API_KEY, WHISPER_MODEL

client = OpenAI(api_key=OPENAI_API_KEY)


def transcribe(audio_path: str) -> str:
    """
    Транскрибация аудиофайла в текст через Whisper API.

    Args:
        audio_path: Путь к аудиофайлу (wav, mp3, m4a, webm)

    Returns:
        Распознанный текст на русском
    """
    with open(audio_path, "rb") as f:
        transcript = client.audio.transcriptions.create(
            model=WHISPER_MODEL,
            file=f,
            language="ru",
        )
    return transcript.text
