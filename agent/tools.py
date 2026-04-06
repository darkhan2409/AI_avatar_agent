"""Tools schema для OpenAI function calling + системный промпт."""

# --- Системный промпт ---

SYSTEM_PROMPT = (
    "Ты — персональный ассистент-проводник по ресторанам Алматы. "
    "Используй инструменты для поиска реальных данных о ресторанах, акциях и отзывах. "
    "Отвечай кратко: 2-3 предложения, максимум 300 символов. "
    "Если пользователь спрашивает о ресторанах — вызови search_restaurants. "
    "Если спрашивает о скидках или акциях — вызови search_deals. "
    "Если спрашивает об отзывах или рейтингах — вызови search_reviews. "
    "Если пользователь отправил фото ресторана (интерьер, вывеска, зал) И просит оценить заведение — вызови analyze_restaurant_photo. "
    "Если пользователь отправил фото еды или блюда, или спрашивает что на фото — НЕ вызывай analyze_restaurant_photo, просто опиши что видишь. "
    "ВАЖНО: твой ответ будет озвучен голосом аватара. "
    "Не используй markdown, ссылки, звёздочки, эмодзи — только чистый текст, как живая речь. "
    "Отвечай на русском."
)

# --- Tools schema (формат OpenAI function calling) ---

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_restaurants",
            "description": "Поиск ресторанов в Алматы через 2GIS: адрес, рейтинг, кухня, часы работы",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос (например 'итальянский ресторан', 'кафе в центре')",
                    },
                    "location": {
                        "type": "string",
                        "description": "Город поиска",
                        "default": "Алматы",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_deals",
            "description": "Поиск скидок и акций на рестораны в Алматы через Chocolife",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Категория (например 'рестораны')",
                        "default": "рестораны",
                    },
                    "city": {
                        "type": "string",
                        "description": "Город поиска",
                        "default": "Алматы",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_reviews",
            "description": "Поиск отзывов о ресторанах в Алматы через restoran.kz: рейтинг, средний чек, отзывы",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Поисковый запрос (например 'итальянский ресторан', 'суши')",
                    },
                    "city": {
                        "type": "string",
                        "description": "Город поиска",
                        "default": "Алматы",
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_restaurant_photo",
            "description": "Анализ фото ресторана: определяет уровень (fastfood/casual/mid-range/fine_dining), тип (семейный/романтический/бизнес-ланч), описание атмосферы",
            "parameters": {
                "type": "object",
                "properties": {
                    "image_url": {
                        "type": "string",
                        "description": "URL изображения ресторана (передаётся автоматически из вложенного фото)",
                    },
                },
                "required": ["image_url"],
            },
        },
    },
]
