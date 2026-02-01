# Функции предоставления доступа к каналу

# bot/utils/access.py
from datetime import datetime, timedelta
from telegram.ext import CallbackContext
from telethon.sync import TelegramClient
from ..config import API_ID, API_HASH, CHANNEL_ID, TOKEN  
from ..database.db import load_subscriptions, save_subscriptions

client = TelegramClient('subscriptionBot', API_ID, API_HASH, system_version="4.16.30-vxMAX", auto_reconnect=True)

async def grant_access(user_id: int, duration_days: int, context: CallbackContext) -> bool:
    try:
        # Проверяем права бота
        bot_admins = await context.bot.get_chat_administrators(CHANNEL_ID)
        bot_id = context.bot.id
        if not any(member.user.id == bot_id for member in bot_admins):
            print(f"Бот не является администратором канала {CHANNEL_ID}")
            return False

        # Разблокируем пользователя
        await context.bot.unban_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        print(f"Пользователь {user_id} разблокирован в канале")

        # Создаём invite link
        invite_link = await context.bot.create_chat_invite_link(
            chat_id=CHANNEL_ID,
            member_limit=1,
            expire_date=None
        )

        # Сохраняем подписку
        subscriptions = load_subscriptions()
        end_time = datetime.now() + timedelta(days=duration_days)
        subscriptions[str(user_id)] = end_time.isoformat()
        save_subscriptions(subscriptions)
        print(f"Подписка для пользователя {user_id} сохранена: {duration_days} дней")

        # Отправляем сообщение
        await context.bot.send_message(
            chat_id=user_id,
            text=f"Спасибо за приобретение подписки на {duration_days} дней! 💞\n"
                 f"Ваша ссылка для входа в канал 👇🏻\n"
                 f"{invite_link.invite_link}"
        )
        return True
    except Exception as e:
        print(f"Ошибка в grant_access для пользователя {user_id}: {e}")
        return False