# MCP-сервер: restoran.kz

Поиск отзывов и информации о ресторанах через restoran.kz (Firecrawl).

## Инструмент

```
search_reviews(query: str, city: str = "Алматы") -> list[RestaurantReview]
```

**Поля ответа:**
- `name` — название ресторана
- `cuisine` — тип кухни
- `average_check` — средний чек (например "5000-8000 тг")
- `rating` — рейтинг (0-5)
- `review_count` — количество отзывов
- `address` — адрес
- `phone` — телефон

## Источник данных

Страница `https://restoran.kz/restaurant?search=<query>` — парсинг через Firecrawl JSON extraction с Pydantic-схемой.

## Кэширование

In-memory кэш по md5-хешу запроса, TTL = 30 минут.

## Переменные окружения

| Переменная | Описание |
|-----------|----------|
| `FIRECRAWL_API_KEY` | API-ключ Firecrawl (бесплатный тариф) |

## Запуск (отдельно, для отладки)

```bash
python mcp_servers/restoran_kz/server.py
```

В продакшене сервер запускается автоматически через FastMCP Client (stdio) из `agent/llm.py`.
