"""MCP-сервер для поиска отзывов о ресторанах через restoran.kz (Firecrawl)."""

from fastmcp import FastMCP
from firecrawl import Firecrawl
from pydantic import BaseModel, Field
from typing import Optional
import json
import os
import hashlib
import time
from dotenv import load_dotenv

load_dotenv()

# --- Константы ---

mcp = FastMCP(name="restoran-kz-reviews")

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
RESTORAN_KZ_URL = "https://restoran.kz/restaurant"
CACHE_TTL = 1800  # 30 мин

_cache: dict = {}


# --- Pydantic-модели ---

class RestaurantReview(BaseModel):
    """Ресторан с отзывами с restoran.kz."""

    name: str = Field(description="Название ресторана")
    cuisine: str = Field(description="Тип кухни (казахская, итальянская и т.д.)")
    average_check: Optional[str] = Field(default=None, description="Средний чек (например '5000-8000 тг')")
    rating: Optional[float] = Field(default=None, description="Рейтинг ресторана (от 0 до 5)")
    review_count: Optional[int] = Field(default=None, description="Количество отзывов")
    address: str = Field(description="Адрес ресторана в Алматы")
    phone: Optional[str] = Field(default=None, description="Телефон ресторана")


class RestaurantReviewList(BaseModel):
    """Список ресторанов — обёртка для Firecrawl extraction."""

    restaurants: list[RestaurantReview] = Field(description="Список всех ресторанов на странице")


# --- MCP Tool ---

@mcp.tool
def search_reviews(query: str, city: str = "Алматы") -> str:
    """
    Поиск отзывов о ресторанах в Алматы через restoran.kz.

    Args:
        query: Поисковый запрос (например "итальянский ресторан", "суши")
        city: Город поиска (по умолчанию "Алматы")

    Returns:
        JSON-список ресторанов с названием, кухней, средним чеком, рейтингом, отзывами, адресом, телефоном
    """
    # Проверяем кэш
    cache_key = hashlib.md5(f"{query}:{city}".encode()).hexdigest()
    if cache_key in _cache:
        timestamp, result = _cache[cache_key]
        if time.time() - timestamp < CACHE_TTL:
            return json.dumps(result, ensure_ascii=False, indent=2)

    try:
        app = Firecrawl(api_key=FIRECRAWL_API_KEY)

        # Формируем URL с поиском
        url = f"{RESTORAN_KZ_URL}?search={query}"

        doc = app.scrape(
            url,
            formats=[{
                "type": "json",
                "schema": RestaurantReviewList.model_json_schema(),
                "prompt": f"Извлеки ВСЕ рестораны со страницы. Для каждого: название, тип кухни, средний чек, рейтинг, количество отзывов, адрес, телефон.",
            }],
        )

        # Извлекаем список из Document.json
        extracted = doc.json if doc.json else {}
        restaurants = extracted.get("restaurants", []) if isinstance(extracted, dict) else []

        # Сохраняем в кэш
        _cache[cache_key] = (time.time(), restaurants)

        return json.dumps(restaurants, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Ошибка парсинга restoran.kz: {e}"}, ensure_ascii=False)


# --- Точка входа ---

if __name__ == "__main__":
    mcp.run()
