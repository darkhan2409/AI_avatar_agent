# MCP-сервер: Chocolife

Поиск скидок, акций и купонов на рестораны через chocolife.me (Firecrawl).

## Инструмент

```
search_deals(category: str = "рестораны", city: str = "Алматы") -> list[Deal]
```

**Поля ответа:**
- `restaurant_name` — название ресторана
- `discount_percent` — процент скидки
- `coupon_price` — цена купона в тенге
- `what_included` — на что скидка (всё меню, банкет, конкретные блюда)

## Источник данных

Страница `https://chocolife.me/restorany-kafe-i-bary/` — парсинг через Firecrawl JSON extraction с Pydantic-схемой.

## Кэширование

In-memory кэш по md5-хешу запроса, TTL = 30 минут.

## Переменные окружения

| Переменная | Описание |
|-----------|----------|
| `FIRECRAWL_API_KEY` | API-ключ Firecrawl (бесплатный тариф) |

## Запуск (отдельно, для отладки)

```bash
python mcp_servers/chocolife/server.py
```

В продакшене сервер запускается автоматически через FastMCP Client (stdio) из `agent/llm.py`.
