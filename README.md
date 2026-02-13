# Girlfriend-only Myanmar Romantic Telegram Bot

A small Telegram bot that replies only to a configured girlfriend username, speaking as a loving Myanmar boyfriend (Burmese support, soft tone, short replies).

Highlights
- Replies only to the username defined in [`bot.GIRLFRIEND_USERNAME`](bot.py).
- Keeps a short conversation memory in [memory_short.json](memory_short.json).
- Uses profile & prompt data in [personal.json](personal.json).
- Core logic in [bot.py](bot.py) — see [`bot.handle_message`](bot.py) and [`bot.load_json`](bot.py).

Requirements
- Python 3.9+
- Recommended packages:
  - python-telegram-bot
  - python-dotenv
  - groq

Quick setup
1. Install dependencies:
   ```sh
   pip install python-telegram-bot python-dotenv groq