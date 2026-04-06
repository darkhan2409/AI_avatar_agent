<div align="center">

# AI Avatar Agent

### Мультимодальный ресторанный гид Алматы с говорящим аватаром

[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)](https://python.org)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o-412991?logo=openai&logoColor=white)](https://openai.com)
[![Gradio](https://img.shields.io/badge/Gradio-6-F97316?logo=gradio&logoColor=white)](https://gradio.app)
[![MCP](https://img.shields.io/badge/MCP-FastMCP-green)](https://github.com/jlowin/fastmcp)
[![fal.ai](https://img.shields.io/badge/fal.ai-TTS%20%2B%20Avatar-purple)](https://fal.ai)

*Спроси голосом, покажи фото, получи ответ от аватара — с клоном твоего голоса*

</div>

---

**Что делает:** пользователь спрашивает о ресторанах Алматы текстом, голосом или фото. Агент ищет реальные данные через MCP-серверы (2GIS, Chocolife, restoran.kz), генерирует ответ, озвучивает клонированным голосом и отвечает видео-аватаром с синхронизацией губ.

<img src="assets/screenshot_ui.PNG" alt="Gradio UI" width="600">

## Демо-видео

> Демо разделено на две части для экономии — каждая генерация видео-аватара стоит ~$1.40.

| Часть | Файл | Что показано |
|-------|------|-------------|
| **1** | `assets/demo_part1.mp4` | Фото ресторана → ресторанный критик + аудио. Голосовой ввод → распознавание + аудио-ответ |
| **2** | `assets/demo_part2.mp4` | Текстовый запрос → MCP-поиск → видео-аватар с lip sync. Повторный вопрос → session memory |

---

## Архитектура

```
          USER INPUT                    BRAIN (LLM + MCP)                    GENERATION
  ┌─────────────────────┐     ┌──────────────────────────┐     ┌──────────────────────────┐
  │                     │     │                          │     │                          │
  │  Text ──────────────┼────►│  LLM (GPT-4o-mini/4o)   │     │  TTS (MiniMax Clone)     │
  │                     │     │         │                │     │         │                │
  │  Audio ── Whisper ──┼────►│    Tool Calls:           │────►│    audio_url             │
  │                     │     │    ├── MCP: 2GIS         │     │         │                │
  │  Image ── base64 ───┼────►│    ├── MCP: Chocolife    │     │  Avatar (Creatify Aurora) │
  │                     │     │    ├── MCP: restoran.kz  │     │         │                │
  └─────────────────────┘     │    └── Skill: Критик     │     │    video_url             │
                              │                          │     │         │                │
                              └──────────────────────────┘     └─────────┼────────────────┘
                                                                         │
                                                                         ▼
                                                               ┌──────────────────┐
                                                               │   Gradio UI      │
                                                               │ text+audio+video │
                                                               └──────────────────┘
```

Pipeline-оркестратор (`agent/pipeline.py`) связывает все шаги. Graceful degradation: если Avatar упал — текст + аудио, если TTS упал — только текст.

## Стек технологий

| Компонент | Технология | Зачем |
|-----------|-----------|-------|
| LLM | GPT-4o-mini / GPT-4o | Генерация ответов. mini для текста, 4o для фото (model routing) |
| ASR | OpenAI Whisper | Голос → текст |
| TTS | fal.ai MiniMax Speech-02-Turbo | Текст → аудио клонированным голосом |
| Voice Clone | fal.ai MiniMax Voice Clone | Одноразовое клонирование голоса |
| Avatar | fal.ai Creatify Aurora | Фото + аудио → видео с lip sync |
| MCP | FastMCP (stdio) | 3 сервера для поиска реальных данных |
| Scraping | Firecrawl | AI-извлечение данных из Chocolife и restoran.kz |
| Maps | 2GIS Places API | REST API для поиска ресторанов |
| UI | Gradio 6 | Веб-интерфейс: чат + аудио + видео |

<details>
<summary><b>Почему 2GIS API + Firecrawl, а не Playwright MCP?</b></summary>

В задании рекомендуется Playwright MCP / Stagehand MCP. Я осознанно выбрал другой подход:

- **2GIS Places API** (REST) — ответ за ~200ms вместо ~5-10 сек у Playwright. Структурированный JSON, не нужен headless-браузер.
- **Firecrawl** — серверный скрапинг с AI-извлечением в JSON по Pydantic-схеме. Не нужен Chrome, не ломается от изменений вёрстки.

**Результат:** MCP-серверы отвечают за 1-3 сек вместо 10-30 сек, что критично — пользователь ждёт ответ аватара.

</details>

## Возможности

| Сценарий | Вход | Выход |
|---------|------|-------|
| Текстовый запрос | "Где поужинать в центре на двоих?" | Поиск 2GIS + акции + отзывы → голос + видео-аватар |
| Голосовой ввод | Запись голоса | Whisper → текст → полный pipeline |
| Фото ресторана | Загрузка фото | Ресторанный критик → уровень + тип + описание |
| Повторный вопрос | "А какой из них ближе к центру?" | Агент помнит контекст (до 20 сообщений) |

## Custom Skill: Ресторанный критик

Самописный skill (`agent/skills.py`), зарегистрированный как tool. LLM вызывает автоматически через function calling при фото ресторана.

Отправляет фото в GPT-4o vision → структурированная оценка:

```json
{
  "level": "mid-range",
  "status": "романтический",
  "description": "Уютный зал с приглушённым светом, рассчитан на пары",
  "confidence": 0.85
}
```

Результат влияет на итоговую рекомендацию агента.

## MCP-серверы

Три независимых FastMCP-сервера, запускаются автоматически как stdio-подпроцессы:

| Сервер | Tool | Источник | Кэш |
|--------|------|---------|------|
| `mcp_servers/twogis/` | `search_restaurants(query, location)` | 2GIS Places API | 1 час |
| `mcp_servers/chocolife/` | `search_deals(category, city)` | chocolife.me (Firecrawl) | 30 мин |
| `mcp_servers/restoran_kz/` | `search_reviews(query, city)` | restoran.kz (Firecrawl) | 30 мин |

> У каждого сервера свой `README.md` с описанием инструмента и полей ответа.

## Структура проекта

```
avatar_project/
├── app.py                          # Gradio UI — точка входа
├── config.py                       # Конфигурация, API-ключи, флаги моков
├── requirements.txt
├── .env.example
│
├── agent/
│   ├── llm.py                      # Agent loop: LLM ↔ tool calls ↔ MCP
│   ├── pipeline.py                 # Оркестратор: ASR → LLM → TTS → Avatar
│   ├── tools.py                    # Схемы инструментов для LLM
│   └── skills.py                   # Custom skill: ресторанный критик
│
├── voice/
│   ├── asr.py                      # Whisper ASR
│   ├── tts.py                      # TTS (fal.ai MiniMax)
│   ├── clone.py                    # Клонирование голоса
│   └── my_voice_sample.m4a         # Аудиосэмпл (10+ сек)
│
├── avatar/
│   ├── generate.py                 # Видео-аватар (fal.ai Creatify Aurora)
│   └── my_photo.JPG                # Фото для аватара
│
├── mcp_servers/
│   ├── twogis/                     # MCP: 2GIS Places API
│   ├── chocolife/                  # MCP: Chocolife (Firecrawl)
│   └── restoran_kz/                # MCP: restoran.kz (Firecrawl)
│
└── assets/
    └── photo.jpg                   # Тестовое фото ресторана
```

## Быстрый старт

```bash
# 1. Виртуальное окружение
python -m venv .venv
.venv\Scripts\activate              # Windows
source .venv/bin/activate           # Linux/Mac

# 2. Зависимости
pip install -r requirements.txt

# 3. Переменные окружения
cp .env.example .env                # заполнить ключи (см. таблицу ниже)

# 4. Клонирование голоса (одноразово)
python voice/clone.py <url-аудио>   # вернёт VOICE_ID → вставить в .env

# 5. Запуск
python app.py                       # → http://127.0.0.1:7860
```

### API-ключи

| Переменная | Где получить |
|-----------|-------------|
| `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com/api-keys) |
| `FAL_KEY` | [fal.ai/dashboard](https://fal.ai/dashboard/keys) |
| `TWOGIS_API_KEY` | [dev.2gis.ru](https://dev.2gis.ru/) — демо, 1000 запросов/месяц |
| `FIRECRAWL_API_KEY` | [firecrawl.dev](https://firecrawl.dev/) — бесплатный тариф |
| `VOICE_ID` | Результат `voice/clone.py` |
| `AVATAR_IMAGE_URL` | URL фото для аватара |

### Режим отладки

```python
# config.py — экономия при разработке
USE_MOCKS = True       # общий флаг
MOCK_TTS = False       # False = реальный TTS даже при USE_MOCKS=True
MOCK_AVATAR = True     # True = пропустить дорогую генерацию видео
```

## Оптимизация стоимости

Три механизма экономии (бонусные баллы):

| Механизм | Где | Эффект |
|---------|-----|--------|
| **Model routing** | `agent/llm.py` | Текст → GPT-4o-mini ($0.001), фото → GPT-4o ($0.01). Экономия ~10x |
| **Кэширование MCP** | Все серверы | md5-хеш → результат. TTL: 1ч / 30мин. Повторные запросы бесплатны |
| **`detail: "low"`** | `agent/llm.py` | Низкое разрешение фото для vision. Экономия ~3-4x на токенах |

## Стоимость

| Сервис | Цена | Примечание |
|--------|------|-----------|
| GPT-4o-mini | ~$0.001/запрос | Текстовые запросы |
| GPT-4o | ~$0.01/запрос | Только с фото |
| Whisper | ~$0.006/мин | Голосовой ввод |
| fal.ai TTS | ~$0.01/запрос | Озвучка |
| fal.ai Avatar | **~$2.50 / 20 сек** | Самый дорогой компонент |
| 2GIS / Firecrawl | Бесплатно | Free tier |

> **Итого:** ~$10-15 за весь проект

## Graceful Degradation

```
Avatar упал     → текст + аудио (без видео)
TTS упал        → только текст
ASR упал        → "Не удалось распознать речь"
MCP-сервер упал → LLM отвечает без данных этого источника
```

## Что можно улучшить

- **Streaming** — потоковый вывод текста вместо ожидания полного ответа
- **Persistent cache** — кэш MCP на диск (сейчас в памяти, теряется при рестарте)
- **Прогресс-бар Avatar** — генерация ~2 мин, нужен WebSocket для отображения
- **Больше MCP** — Google Maps, TripAdvisor, Instagram
- **RAG** — векторная база знаний о ресторанах
- **Деплой** — Docker + облако
