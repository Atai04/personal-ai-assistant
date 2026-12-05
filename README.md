---
title: Personal AI Assistant
emoji: 🤖
colorFrom: yellow
colorTo: indigo
sdk: gradio
sdk_version: 5.29.0
app_file: app.py
pinned: false
license: mit
---

# Personal AI Assistant

**Live Demo (Hugging Face Spaces):** [https://huggingface.co/spaces/Atai04/personal-ai-assistant](https://huggingface.co/spaces/Atai04/personal-ai-assistant)

A personal AI assistant powered by the Anthropic Claude API. The project includes a Gradio web interface, persistent chat history with SQLite, and optional Telegram notifications for new messages.

**Developer:** [Atai Beisheev](https://github.com/Atai04)

---

## Features

- 🤖 Chat with Anthropic Claude using a context-aware conversation
- 💬 Persistent chat history stored in SQLite
- 📲 Optional Telegram notifications for incoming messages
- 🎨 Simple dark-themed interface with custom CSS
- 🆕 Start a new chat session with a single click
- 📱 Responsive layout for desktop and mobile

## Tech Stack

| Layer | Technology |
| --- | --- |
| LLM | Anthropic Claude API (`claude-haiku-4-5`) |
| Frontend | Gradio 6.x |
| Database | SQLite |
| Notifications | Telegram Bot API |
| Language | Python 3.12 |

## Installation

Clone the repository:

```bash
git clone https://github.com/Atai04/personal-ai-chatbot.git
cd personal-ai-chatbot
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
ANTHROPIC_API_KEY=your_anthropic_api_key
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

Run the application:

```bash
python3 app.py
```

Then open:

```
http://127.0.0.1:7860
```

## Project Structure

```text
├── app.py               # Main application
├── bot_avatar.png       # Assistant avatar
├── user_avatar.png      # User avatar
├── favicon.png          # Browser icon
├── requirements.txt     # Project dependencies
├── .env                 # Environment variables (not tracked)
└── chat_history.db      # SQLite database (created automatically)
```

## Roadmap

- [ ] Real-time response streaming
- [x] Deploy to Hugging Face Spaces
- [ ] Basic usage statistics

## License

This project is licensed under the MIT License.
