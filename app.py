"""Gradio UI — интерфейс AI Restaurant Guide."""

import tempfile
import gradio as gr
import httpx
from agent.pipeline import run_pipeline
from config import USE_MOCKS, MOCK_TTS, MOCK_AVATAR


async def download_file(url: str, suffix: str) -> str | None:
    """Скачивает файл по URL в temp-файл, возвращает локальный путь."""
    if not url:
        return None
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(url, follow_redirects=True, timeout=60)
            resp.raise_for_status()
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
            tmp.write(resp.content)
            tmp.close()
            return tmp.name
    except Exception as e:
        print(f"  [Download error] {e}")
        return None


custom_css = """
.gradio-container {
    max-width: 960px !important;
    margin: auto !important;
}
#header {
    text-align: center;
    margin-bottom: 8px;
}
#header h1 {
    font-size: 1.8rem;
    margin-bottom: 2px;
}
#header p {
    color: #666;
    font-size: 1rem;
}
#chatbot {
    border-radius: 12px;
}
#video-output {
    border-radius: 12px;
}
"""


async def respond(message, audio, image, history, chat_history):
    """Обработка запроса: text/audio/image → pipeline → ответ."""
    result = await run_pipeline(
        text=message or None,
        audio_path=audio or None,
        image_path=image or None,
        history=history,
    )

    response_text = result["text"]
    audio_url = result.get("audio_url")
    video_url = result.get("video_url")

    # Сообщение пользователя для отображения
    user_msg = message or ("[голосовое сообщение]" if audio else "[фото]")

    # Обновляем историю диалога для LLM
    history.append({"role": "user", "content": user_msg})
    history.append({"role": "assistant", "content": response_text})

    # Обновляем чат (Gradio 6 — формат {"role", "content"})
    chat_history.append({"role": "user", "content": user_msg})
    chat_history.append({"role": "assistant", "content": response_text})

    # Скачиваем файлы локально — Gradio зависает на удалённых URL
    # Мок-URL фейковые, скачивать нечего
    audio_path = await download_file(audio_url, ".mp3") if not (USE_MOCKS and MOCK_TTS) else None
    video_path = await download_file(video_url, ".mp4") if not (USE_MOCKS and MOCK_AVATAR) else None

    return chat_history, audio_path, video_path, history, "", None, None


with gr.Blocks(title="AI Restaurant Guide — Алматы") as demo:

    # Заголовок
    with gr.Column(elem_id="header"):
        gr.Markdown("# AI Restaurant Guide — Алматы")
        gr.Markdown("Персональный ассистент-проводник по ресторанам")

    # Session state для истории диалога
    history_state = gr.State([])

    with gr.Row():
        # Левая колонка — чат
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(
                height=400,
                elem_id="chatbot",
                label="Диалог",
                placeholder="Задайте вопрос о ресторанах Алматы...",
            )

            with gr.Row():
                text_input = gr.Textbox(
                    placeholder="Где поужинать в центре на двоих, бюджет 15 000?",
                    show_label=False,
                    scale=4,
                )
                submit_btn = gr.Button("Отправить", variant="primary", scale=1)

            with gr.Row():
                audio_input = gr.Audio(type="filepath", label="Голосовой ввод")
                image_input = gr.Image(type="filepath", label="Фото блюда/ресторана")

        # Правая колонка — медиа-ответ
        with gr.Column(scale=1):
            video_output = gr.Video(label="Видео-аватар", elem_id="video-output")
            audio_output = gr.Audio(label="Аудио-ответ")

    # Обработчики
    inputs = [text_input, audio_input, image_input, history_state, chatbot]
    outputs = [chatbot, audio_output, video_output, history_state, text_input, audio_input, image_input]

    submit_btn.click(fn=respond, inputs=inputs, outputs=outputs)
    text_input.submit(fn=respond, inputs=inputs, outputs=outputs)


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft(), css=custom_css, ssr_mode=False)
