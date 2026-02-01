# Inline клавиатуры (кноки)

# bot/keyboards/inline.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import uuid

def get_start_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Преимущества", callback_data=f"advantages_{uuid.uuid4()}")],
        [InlineKeyboardButton("Войти в канал", callback_data=f"join_channel_{uuid.uuid4()}")]
    ])

def get_pricing_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Доступ на 3 дня - 69 руб", callback_data=f"price_3days_{uuid.uuid4()}")],
        [InlineKeyboardButton("Доступ на месяц - 249 руб", callback_data=f"price_1month_{uuid.uuid4()}")],
        [InlineKeyboardButton("Доступ на 3 месяца - 749 руб", callback_data=f"price_3months_{uuid.uuid4()}")]
    ])

def get_advantages_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Войти в канал", callback_data=f"join_channel_{uuid.uuid4()}")]
    ])

def get_payment_methods_keyboard(amount: int, duration: int):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Карты РФ", callback_data=f"pay_rfcards_{amount}_{duration}_{uuid.uuid4()}")],
        [InlineKeyboardButton("USDT TRC20", callback_data=f"pay_trc20_{amount}_{duration}_{uuid.uuid4()}")],
        [InlineKeyboardButton("⭐ Telegram Stars", callback_data=f"pay_stars_{amount}_{duration}_{uuid.uuid4()}")]
    ])

def get_payment_instructions_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Отправить скриншот", callback_data=f"send_screenshot_{uuid.uuid4()}")],
        [InlineKeyboardButton("Отмена", callback_data=f"cancel_{uuid.uuid4()}")]
    ])

def get_admin_screenshot_keyboard(user_id: int, usdt_3days: float, usdt_1month: float, usdt_3months: float):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"доступ на 3 дня 69р/{usdt_3days} USDT", callback_data=f"access_3days_{user_id}")],
        [InlineKeyboardButton(f"доступ на месяц 249р/{usdt_1month} USDT", callback_data=f"access_1month_{user_id}")],
        [InlineKeyboardButton(f"доступ на 3 месяца 749р/{usdt_3months} USDT", callback_data=f"access_3months_{user_id}")],
        [InlineKeyboardButton("Заблокировать пользователя на 5 дней", callback_data=f"block_{user_id}")]
    ])

def get_expired_subscription_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("приобрести", callback_data=f"join_channel_{uuid.uuid4()}")]
    ])

def get_reminder_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Доступ на 3 дня - 69 руб", callback_data=f"price_3days_{uuid.uuid4()}")],
        [InlineKeyboardButton("Доступ на месяц - 249 руб", callback_data=f"price_1month_{uuid.uuid4()}")],
        [InlineKeyboardButton("Доступ на 3 месяца - 749 руб", callback_data=f"price_3months_{uuid.uuid4()}")]
    ])