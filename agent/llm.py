"""Agent loop: LLM + tool calling + MCP-серверы + session memory."""

import json
import base64
from openai import AsyncOpenAI
from fastmcp import Client

from config import OPENAI_API_KEY, LLM_MODEL, LLM_MODEL_VISION, LLM_MAX_TOKENS, MAX_HISTORY_MESSAGES
from agent.tools import TOOLS, SYSTEM_PROMPT
from agent.skills import analyze_restaurant_photo

# --- Константы ---

openai_client = AsyncOpenAI(api_key=OPENAI_API_KEY)

# Маппинг: имя tool → путь к MCP-серверу
MCP_SERVERS = {
    "search_restaurants": "mcp_servers/twogis/server.py",
    "search_deals": "mcp_servers/chocolife/server.py",
    "search_reviews": "mcp_servers/restoran_kz/server.py",
}


# --- Утилиты ---

def encode_image(image_path: str) -> str:
    """Кодирование изображения в base64 для GPT-4o-mini vision."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode()


# --- MCP-вызов ---

async def call_mcp_tool(tool_name: str, arguments: dict) -> str:
    """
    Вызов MCP-tool через FastMCP клиент (stdio subprocess).

    Args:
        tool_name: Имя инструмента (например 'search_restaurants')
        arguments: Аргументы для инструмента

    Returns:
        Текстовый результат от MCP-сервера
    """
    server_path = MCP_SERVERS.get(tool_name)
    if not server_path:
        return json.dumps({"error": f"Неизвестный инструмент: {tool_name}"})

    async with Client(server_path) as client:
        result = await client.call_tool(tool_name, arguments)
        return result.content[0].text


# --- Agent loop ---

async def agent_chat(user_text: str, image_data: str = None, history: list = None) -> str:
    """
    Главная функция агента: отправляет запрос в LLM, обрабатывает tool calls через MCP.

    Args:
        user_text: Текст запроса пользователя
        image_data: Base64-строка изображения (для vision, Task 5)
        history: История сообщений [{role, content}, ...]

    Returns:
        Текстовый ответ агента
    """
    if history is None:
        history = []

    # Формируем messages: system + история + новое сообщение
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Обрезаем историю до лимита
    trimmed = history[-MAX_HISTORY_MESSAGES:]
    messages.extend(trimmed)

    # Новое сообщение пользователя
    current_image_url = None
    if image_data:
        # Vision: текст + изображение (Task 5)
        current_image_url = f"data:image/jpeg;base64,{image_data}"
        messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": user_text},
                {"type": "image_url", "image_url": {"url": current_image_url, "detail": "low"}},
            ],
        })
    else:
        messages.append({"role": "user", "content": user_text})

    # Model routing: фото → gpt-4o, без фото → gpt-4o-mini
    model = LLM_MODEL_VISION if image_data else LLM_MODEL

    # Agent loop: LLM → tool_calls → MCP → LLM → ... → финальный ответ
    for _ in range(5):  # макс 5 итераций (защита от бесконечного цикла)
        response = await openai_client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            max_tokens=LLM_MAX_TOKENS,
        )

        choice = response.choices[0]

        # Если LLM не вызывает tools — возвращаем текст
        if choice.finish_reason != "tool_calls":
            return choice.message.content or "Не удалось получить ответ."

        # LLM хочет вызвать tools — обрабатываем каждый
        assistant_msg = choice.message.model_dump()
        messages.append(assistant_msg)

        for tool_call in choice.message.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments)

            log_args = {k: v for k, v in fn_args.items() if k != "image_url"}
            print(f"  [tool] {fn_name}({log_args})" if log_args else f"  [tool] {fn_name}()")

            try:
                if fn_name == "analyze_restaurant_photo":
                    # Custom skill — вызов напрямую (не MCP)
                    # Всегда используем реальное фото пользователя (LLM выдумывает URL)
                    image_url = current_image_url or fn_args.get("image_url")
                    data = await analyze_restaurant_photo(image_url)
                    result = json.dumps(data, ensure_ascii=False)
                else:
                    result = await call_mcp_tool(fn_name, fn_args)
            except Exception as e:
                result = json.dumps({"error": f"Ошибка вызова {fn_name}: {e}"})

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result,
            })

    return "Превышен лимит итераций агента."
