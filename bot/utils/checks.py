# Проверки подписок, напоминаний

# bot/utils/checks.py
from datetime import datetime, timedelta
from telegram.ext import CallbackContext
from telethon.sync import TelegramClient
from telethon.tl.functions.channels import GetParticipantsRequest
from telethon.tl.types import ChannelParticipantsSearch
from ..config import API_ID, API_HASH, CHANNEL_ID, TOKEN, ADMIN_IDS 
from ..database.db import load_subscriptions, save_subscriptions, load_napomni, save_napomni, is_user_blocked  
from ..keyboards.inline import get_expired_subscription_keyboard, get_reminder_keyboard  

client = TelegramClient('subscriptionBot', API_ID, API_HASH, system_version="4.16.30-vxMAX", auto_reconnect=True)

async def check_subscriptions(context: CallbackContext):
    subscriptions = load_subscriptions()
    current_time = datetime.now()

    try:
        await client.start(bot_token=TOKEN)
        channel = await client.get_entity(CHANNEL_ID)
        all_members = []
        offset = 0
        limit = 200
        while True:
            participants = await client(GetParticipantsRequest(
                channel=channel,
                filter=ChannelParticipantsSearch(''),
                offset=offset,
                limit=limit,
                hash=0
            ))
            if not participants.users:
                break
            all_members.extend([user.id for user in participants.users])
            offset += len(participants.users)

        bot_admins = await context.bot.get_chat_administrators(CHANNEL_ID)
        admin_set = set(ADMIN_IDS) | {member.user.id for member in bot_admins} | {context.bot.id}

        for member_id in all_members:
            if member_id in admin_set:
                print(f"Пропускаем пользователя {member_id} - администратор или бот")
                continue

            if str(member_id) in subscriptions:
                end_time = datetime.fromisoformat(subscriptions[str(member_id)])
                if current_time > end_time:
                    await _ban_and_notify(context, member_id, "Ваша подписка истекла. Приобретите новую, чтобы получить доступ к каналу.")
                    del subscriptions[str(member_id)]
            else:
                await _ban_and_notify(context, member_id, "У вас нет активной подписки. Приобретите подписку, чтобы получить доступ к каналу!")

        save_subscriptions(subscriptions)
    except Exception as e:
        print(f"Ошибка при проверке подписок: {e}")
    finally:
        await client.disconnect()

async def _ban_and_notify(context: CallbackContext, user_id: int, message: str):
    try:
        await context.bot.ban_chat_member(CHANNEL_ID, user_id)
        print(f"Пользователь {user_id} исключен из канала")
        await context.bot.send_message(
            chat_id=user_id,
            text=message,
            reply_markup=get_expired_subscription_keyboard()
        )
    except Exception as e:
        print(f"Не удалось исключить пользователя {user_id}: {e}")

async def check_reminders(context: CallbackContext):
    napomni = load_napomni()
    subscriptions = load_subscriptions()
    current_time = datetime.now()

    for user_id_str, data in napomni.items():
        user_id = int(user_id_str)
        if data["reminder_sent"]:
            continue

        start_time = datetime.fromisoformat(data["start_time"])
        if (current_time - start_time).total_seconds() < 2 * 24 * 60 * 60:
            continue

        if str(user_id) in subscriptions and current_time < datetime.fromisoformat(subscriptions[str(user_id)]):
            continue

        if is_user_blocked(user_id):
            continue

        try:
            await context.bot.send_message(
                chat_id=user_id,
                text="Привет. Пришло время выходить на новый этап! Ты ведь не хочешь пропустить новый оффер?\n"
                     "Выбери нужный вариант 👇",
                reply_markup=get_reminder_keyboard()
            )
            napomni[user_id_str]["reminder_sent"] = True
            save_napomni(napomni)
        except Exception as e:
            print(f"Не удалось отправить напоминание пользователю {user_id}: {e}")