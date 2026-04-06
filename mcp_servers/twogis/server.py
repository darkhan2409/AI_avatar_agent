"""MCP-сервер для поиска ресторанов через 2GIS Places API."""

from fastmcp import FastMCP
from pydantic import BaseModel
from typing import Optional
import httpx
import json
import os
import hashlib
import time
from dotenv import load_dotenv

load_dotenv()

# --- Константы ---

mcp = FastMCP(name="2gis-restaurants")

TWOGIS_API_KEY = os.getenv("TWOGIS_API_KEY", "")
BASE_URL = "https://catalog.api.2gis.com/3.0/items"
ALMATY_COORDS = "76.9286,43.2567"  # долгота, широта центра Алматы
FIELDS = "items.point,items.schedule,items.rubrics,items.reviews,items.contact_groups"
CACHE_TTL = 3600  # 1 час

_cache: dict = {}


# --- Pydantic-модель ---

class Restaurant(BaseModel):
    """Ресторан из 2GIS."""

    name: str
    address: str
    rating: Optional[float] = None
    review_count: Optional[int] = None
    cuisine: Optional[str] = None
    working_hours: Optional[str] = None


# --- Вспомогательные функции ---

def _format_schedule(schedule: dict) -> str:
    """
    Форматирование расписания из 2GIS в читаемую строку.

    Пример: "Пн-Чт 09:00-23:00, Пт-Сб 09:00-24:00, Вс 09:00-23:00"
    """
    day_names = {
        "Mon": "Пн", "Tue": "Вт", "Wed": "Ср", "Thu": "Чт",
        "Fri": "Пт", "Sat": "Сб", "Sun": "Вс",
    }
    day_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    # Собираем часы по дням
    day_hours = {}
    for day in day_order:
        if day in schedule:
            hours_list = schedule[day].get("working_hours", [])
            if hours_list:
                h = hours_list[0]
                day_hours[day] = f"{h['from']}-{h['to']}"

    if not day_hours:
        return None

    # Группируем последовательные дни с одинаковыми часами
    groups = []
    current_days = []
    current_hours = None

    for day in day_order:
        hours = day_hours.get(day)
        if hours == current_hours:
            current_days.append(day)
        else:
            if current_days:
                groups.append((current_days, current_hours))
            current_days = [day] if hours else []
            current_hours = hours

    if current_days:
        groups.append((current_days, current_hours))

    # Форматируем
    parts = []
    for days, hours in groups:
        if not hours:
            continue
        if len(days) == 1:
            parts.append(f"{day_names[days[0]]} {hours}")
        else:
            parts.append(f"{day_names[days[0]]}-{day_names[days[-1]]} {hours}")

    return ", ".join(parts) if parts else None


def _parse_restaurant(item: dict) -> dict:
    """
    Извлечение данных ресторана из ответа 2GIS API.

    Args:
        item: Один элемент из result.items ответа API

    Returns:
        Словарь с полями ресторана
    """
    # Кухня — из рубрик
    cuisine = None
    rubrics = item.get("rubrics", [])
    if rubrics:
        cuisine = ", ".join(r.get("name", "") for r in rubrics[:2])

    # Часы работы — из расписания
    working_hours = None
    schedule = item.get("schedule")
    if schedule:
        working_hours = _format_schedule(schedule)

    # Рейтинг и количество отзывов
    rating = None
    review_count = None
    reviews = item.get("reviews")
    if reviews:
        rating = reviews.get("general_rating")
        review_count = reviews.get("general_review_count")

    return Restaurant(
        name=item.get("name", "Без названия"),
        address=item.get("address_name", "Адрес не указан"),
        rating=rating,
        review_count=review_count,
        cuisine=cuisine,
        working_hours=working_hours,
    ).model_dump()


# --- MCP Tool ---

@mcp.tool
async def search_restaurants(query: str, location: str = "Алматы") -> str:
    """
    Поиск ресторанов через 2GIS Places API.

    Args:
        query: Поисковый запрос (например "итальянский ресторан", "кафе в центре")
        location: Город поиска (по умолчанию Алматы)

    Returns:
        JSON-список ресторанов с названием, адресом, рейтингом, кухней, часами работы, телефоном
    """
    # Проверяем кэш
    cache_key = hashlib.md5(f"{query}:{location}".encode()).hexdigest()
    if cache_key in _cache:
        timestamp, result = _cache[cache_key]
        if time.time() - timestamp < CACHE_TTL:
            return json.dumps(result, ensure_ascii=False, indent=2)

    # Запрос к 2GIS API
    try:
        params = {
            "q": query,
            "key": TWOGIS_API_KEY,
            "location": ALMATY_COORDS,
            "fields": FIELDS,
            "page_size": 10,
        }

        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(BASE_URL, params=params)
            data = response.json()

        items = data.get("result", {}).get("items", [])
        restaurants = [_parse_restaurant(item) for item in items]

        # Сохраняем в кэш
        _cache[cache_key] = (time.time(), restaurants)

        return json.dumps(restaurants, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Ошибка поиска: {e}"}, ensure_ascii=False)


# --- Точка входа ---

if __name__ == "__main__":
    mcp.run()
