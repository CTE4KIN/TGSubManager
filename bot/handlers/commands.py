# Обработчики команд (/start, /ras, /NoMoney, /stat, /price)

# bot/handlers/commands.py
from telegram import Update
from telegram.ext import CallbackContext
from ..config import ADMIN_IDS  
from ..database.db import load_nomoney_stats, load_stats, load_users, add_user, record_start_time  
from ..keyboards.inline import get_start_keyboard  
from ..utils.notifications import send_notification_http  
from .messages import show_pricing  
from .. import database

async def start(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    add_user(user_id)
    record_start_time(user_id)

    if database.db.is_user_blocked(user_id):
        await update.message.reply_text("Вы заблокированы и не можете пользоваться ботом.")
        return

    await update.message.reply_text(
        "Привет! Рад, что ты с нами 👋\n"
        "Мы поможем тебе получить доступ к эксклюзивным вакансиям без задержек в лучшем виде.\n\n"
        "Выбери нужный вариант 👇",
        reply_markup=get_start_keyboard(),
        reply_to_message_id=update.message.message_id
    )

async def broadcast(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только администраторам.")
        return
    context.user_data["waiting_for_broadcast"] = True
    await update.message.reply_text("Привет, что отправляем? Жду сообщение.")

async def show_nomoney_stats_cmd(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только администраторам.")
        return
    stats = load_nomoney_stats()
    total_users = len(load_users())
    message = (
        "📊 Статистика нажатий кнопок выбора тарифов:\n\n"
        f"Доступ на 3 дня (69 руб): {total_users}/{stats['3_days']} раз\n"
        f"Доступ на месяц (249 руб): {total_users}/{stats['1_month']} раз\n"
        f"Доступ на 3 месяца (749 руб): {total_users}/{stats['3_months']} раз"
    )
    await update.message.reply_text(message)

async def show_stats_cmd(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("Эта команда доступна только администраторам.")
        return
    stats = load_stats()
    total_users = len(load_users())
    message = (
        "✅ Предоставленные доступы:\n\n"
        f"Доступ на 3 дня (69 руб): {total_users}/{stats['3_days']} раз\n"
        f"Доступ на месяц (249 руб): {total_users}/{stats['1_month']} раз\n"
        f"Доступ на 3 месяца (749 руб): {total_users}/{stats['3_months']} раз"
    )
    await update.message.reply_text(message)

async def price(update: Update, context: CallbackContext):
    await show_pricing(update, context)