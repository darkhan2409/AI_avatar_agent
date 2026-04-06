# MCP-сервер: 2GIS

Поиск ресторанов, кафе и баров в Алматы через 2GIS Places API.

## Инструмент

```
search_restaurants(query: str, location: str = "Алматы") -> list[Restaurant]
```

**Поля ответа:**
- `name` — название ресторана
- `address` — адрес
- `rating` — рейтинг (0-5)
- `review_count` — количество отзывов
- `cuisine` — тип кухни (из рубрик 2GIS)
- `working_hours` — часы работы

## Источник данных

2GIS Places API (`catalog.api.2gis.com/3.0/items`). Координаты центра Алматы захардкожены.

## Кэширование

In-memory кэш по md5-хешу запроса, TTL = 1 час.

## Переменные окружения

| Переменная | Описание |
|-----------|----------|
| `TWOGIS_API_KEY` | API-ключ 2GIS (демо, 1000 запросов/месяц) |

## Запуск (отдельно, для отладки)

```bash
python mcp_servers/twogis/server.py
```

В продакшене сервер запускается автоматически через FastMCP Client (stdio) из `agent/llm.py`.
