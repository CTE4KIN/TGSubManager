# Функции работы с курсом USDT

# bot/utils/rates.py
import requests
from datetime import datetime
from ..database.db import load_usdt_rate, save_usdt_rate

def get_usdt_to_rub_rate() -> float:
    saved_data = load_usdt_rate()
    default_rate = saved_data["rate"]

    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=tether&vs_currencies=rub"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            new_rate = data["tether"]["rub"]
            save_usdt_rate(new_rate)
            print(f"Курс USDT/RUB успешно обновлён: {new_rate}")
            return new_rate
        else:
            print(f"Ошибка при получении курса USDT/RUB: {response.status_code}")
            return default_rate
    except Exception as e:
        print(f"Ошибка при запросе курса USDT/RUB: {e}")
        return default_rate

async def update_usdt_rate(context):
    try:
        rate = get_usdt_to_rub_rate()
        print(f"Периодическое обновление курса USDT/RUB: {rate}")
    except Exception as e:
        print(f"Ошибка при периодическом обновлении курса: {e}")

def convert_rub_to_usdt(rub_amount: float) -> float:
    rate = get_usdt_to_rub_rate()
    usdt_amount = rub_amount / rate
    return round(usdt_amount, 2)