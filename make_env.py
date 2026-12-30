"""Создаёт файл .env со случайным SECRET_KEY и секретным адресом админки.

Запуск:  python make_env.py
Если .env уже есть, ничего не меняет.
"""
import secrets
from pathlib import Path

env = Path(__file__).resolve().parent / ".env"

if env.exists():
    print(".env уже есть, не трогаю. Сравните его с .env.example.")
else:
    text = (env.parent / ".env.example").read_text(encoding="utf-8")
    admin_url = f"panel-{secrets.token_hex(6)}/"
    text = text.replace("SECRET_KEY=change-me", f"SECRET_KEY={secrets.token_urlsafe(50)}")
    text = text.replace("ADMIN_URL=change-me/", f"ADMIN_URL={admin_url}")
    env.write_text(text, encoding="utf-8")
    print(".env создан.")
    print(f"Ваша скрытая админка: http://127.0.0.1:8000/{admin_url}")
    print("Сохраните этот адрес и никому не показывайте.")
