import os
from dotenv import load_dotenv

load_dotenv()

# --- API-ключи ---
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
FAL_KEY = os.getenv("FAL_KEY", "")
TWOGIS_API_KEY = os.getenv("TWOGIS_API_KEY", "")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")

# --- Голос и аватар ---
VOICE_ID = os.getenv("VOICE_ID", "")
AVATAR_IMAGE_URL = os.getenv("AVATAR_IMAGE_URL", "")

# --- Модели ---
LLM_MODEL = "gpt-4o-mini"
LLM_MODEL_VISION = "gpt-4o"  # для запросов с фото (model routing)
WHISPER_MODEL = "whisper-1"
TTS_MODEL = "fal-ai/minimax/speech-02-turbo"
VOICE_CLONE_MODEL = "fal-ai/minimax/voice-clone"
AVATAR_MODEL = "fal-ai/creatify/aurora"

# --- Параметры генерации ---
LLM_MAX_TOKENS = 200
MAX_HISTORY_MESSAGES = 20
CACHE_TTL_2GIS = 3600        # 1 час
CACHE_TTL_CHOCOLIFE = 1800   # 30 мин

# --- Моки (True = не вызывать дорогие API при отладке) ---
USE_MOCKS = True          # общий флаг (TTS + Avatar)
MOCK_TTS = False           # отдельно: False = реальный TTS даже при USE_MOCKS
MOCK_AVATAR = True         # отдельно: True = мок аватара