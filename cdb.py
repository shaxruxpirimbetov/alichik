"""ВНИМАНИЕ: удаляет базу данных и все миграции. Только для разработки!"""
import os

if input("Удалить базу (все посты, аккаунты, партии) и миграции? Напишите да: ") != "да":
    raise SystemExit("Отменено.")

if os.path.exists("db.sqlite3"):
    os.remove("db.sqlite3")

for app in ["user", "profiles", "games", "music", "posts", "chess_game"]:
    folder = f"apps/{app}/migrations"
    for file in os.listdir(folder):
        if file not in ["__pycache__", "__init__.py"]:
            os.remove(f"{folder}/{file}")
    print(f"{app}: миграции очищены")
