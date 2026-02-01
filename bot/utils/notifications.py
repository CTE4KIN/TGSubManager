# Функции отправки уведомлений

# bot/utils/notifications.py
import requests
from telegram.ext import Application
from ..config import ADMIN_IDS, TOKEN

async def send_notification(application: Application, message: str) -> None:
    try:
        for admin_id in ADMIN_IDS:
            await application.bot.send_message(chat_id=admin_id, text=message)
        print(f"Уведомление отправлено администраторам: {message}")
    except Exception as e:
        print(f"Ошибка при отправке уведомления администратору {admin_id}: {e}")

def send_notification_http(message: str) -> None:
    try:
        for admin_id in ADMIN_IDS:
            url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
            payload = {
                "chat_id": admin_id,
                "text": message,
                "parse_mode": "HTML"
            }
            response = requests.post(url, data=payload)
            if response.status_code == 200:
                print(f"Уведомление отправлено администратору {admin_id}: {message}")
            else:
                print(f"Ошибка отправки уведомления администратору {admin_id}: {response.text}")
    except Exception as e:
        print(f"Ошибка при отправке HTTP уведомления: {e}")