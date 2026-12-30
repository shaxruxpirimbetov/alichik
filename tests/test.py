# Быстрая проверка запущенного сервера: python tests/test.py
from decouple import config
import requests

url = config("MY_URL", default="http://127.0.0.1:8000")
print(requests.get(url + "/api/profile/").json())
