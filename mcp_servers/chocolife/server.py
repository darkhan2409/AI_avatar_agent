"""MCP-сервер для поиска акций ресторанов через Chocolife (Firecrawl)."""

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

mcp = FastMCP(name="chocolife-deals")

FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY", "")
CHOCOLIFE_URL = "https://chocolife.me/restorany-kafe-i-bary/"
CACHE_TTL = 1800  # 30 мин

_cache: dict = {}


# --- Pydantic-модель ---

class Deal(BaseModel):
    """Акция ресторана с Chocolife."""

    restaurant_name: str = Field(description="Название ресторана или кафе")
    discount_percent: Optional[int] = Field(default=None, description="Процент скидки (число, например 40)")
    coupon_price: Optional[int] = Field(default=None, description="Цена купона в тенге")
    what_included: str = Field(description="На что именно скидка: на всё меню, на конкретные блюда, на банкет и т.д.")


class DealList(BaseModel):
    """Список акций — обёртка для Firecrawl extraction."""

    deals: list[Deal] = Field(description="Список всех акций ресторанов на странице")


# --- MCP Tool ---

@mcp.tool
def search_deals(category: str = "рестораны", city: str = "Алматы") -> str:
    """
    Поиск скидок и акций на рестораны в Алматы через Chocolife.

    Args:
        category: Категория поиска (по умолчанию "рестораны")
        city: Город поиска (по умолчанию "Алматы")

    Returns:
        JSON-список акций с названием, рестораном, ценами, скидкой, описанием
    """
    # Проверяем кэш
    cache_key = hashlib.md5(f"{category}:{city}".encode()).hexdigest()
    if cache_key in _cache:
        timestamp, result = _cache[cache_key]
        if time.time() - timestamp < CACHE_TTL:
            return json.dumps(result, ensure_ascii=False, indent=2)

    try:
        app = Firecrawl(api_key=FIRECRAWL_API_KEY)

        # scrape() возвращает Document, JSON extraction попадает в Document.json
        # Используем DealList как обёртку чтобы Firecrawl вернул массив
        doc = app.scrape(
            CHOCOLIFE_URL,
            formats=[{
                "type": "json",
                "schema": DealList.model_json_schema(),
                "prompt": "Извлеки ВСЕ акции ресторанов и кафе со страницы. Для каждой акции обязательно укажи: название ресторана, процент скидки, цену купона, НА ЧТО ИМЕННО скидка (на всё меню, на конкретные блюда, на банкет и т.д.), полное описание акции БЕЗ обрезки, ссылку.",
            }],
        )

        # Извлекаем список акций из Document.json
        extracted = doc.json if doc.json else {}
        deals = extracted.get("deals", []) if isinstance(extracted, dict) else []

        # Сохраняем в кэш
        _cache[cache_key] = (time.time(), deals)

        return json.dumps(deals, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": f"Ошибка парсинга Chocolife: {e}"}, ensure_ascii=False)


# --- Точка входа ---

if __name__ == "__main__":
    mcp.run()
