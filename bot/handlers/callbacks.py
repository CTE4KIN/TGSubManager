# Обработчик callback_query (button_callback)

# bot/handlers/callbacks.py
from telegram import Update
from telegram.ext import CallbackContext
from ..database.db import is_user_blocked, update_nomoney_stats   
from ..keyboards.inline import get_advantages_keyboard   
from .messages import show_pricing, show_payment_methods, send_payment_instructions  
from ..utils.access import grant_access   
from ..database.db import update_stats  
from ..utils.rates import convert_rub_to_usdt   
from datetime import datetime, timedelta
from ..database.db import save_blacklist, load_blacklist   

async def button_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    await query.answer()

    callback_data = query.data
    user_id = query.from_user.id

    if is_user_blocked(user_id) and not callback_data.startswith(("access_", "block_")):
        await query.message.edit_text("Вы заблокированы и не можете пользоваться ботом.")
        return

    if callback_data.startswith("join_channel_"):
        await show_pricing(update, context)
    elif callback_data.startswith("advantages_"):
        await query.message.reply_text(
            "В чем преимущество нашего агрегатора перед другими ❓\n\n"
            "1 - Шанс получить оффер выше! Конкуренция ниже из-за ограниченного доступа. 😉\n\n"
            "2 - Вы сразу получаете информацию о вакансии без задержек! В публичном канале задержка 1 час. ⏱\n\n"
            "3 - Нет рекламы, и прочего шума. \n\n"
            "4 - Активная модерация, скажи нет скаму! 👁\n\n"
            "5 - Парсинг вакансий из Авито - Лучше больше, чем меньше, неправда ли?\n\n"
            "6 - Подписка за звезды обрабатывается моментально. \n\n"
            "7 - Не дня без работы! Каждый день актуальные заказы 📈",
            reply_markup=get_advantages_keyboard()
        )
    elif callback_data.startswith("price_3days_"):
        update_nomoney_stats(3)
        await show_payment_methods(query.message, 69, 3, context)
    elif callback_data.startswith("price_1month_"):
        update_nomoney_stats(30)
        await show_payment_methods(query.message, 249, 30, context)
    elif callback_data.startswith("price_3months_"):
        update_nomoney_stats(90)
        await show_payment_methods(query.message, 749, 90, context)
    elif callback_data.startswith("pay_rfcards_"):
        parts = callback_data.split("_")
        amount = int(parts[2])
        duration = int(parts[3])
        await send_payment_instructions(query.message, amount, duration, "rfcards", context)
    elif callback_data.startswith("pay_trc20_"):
        parts = callback_data.split("_")
        amount = int(parts[2])
        duration = int(parts[3])
        await send_payment_instructions(query.message, amount, duration, "trc20", context)
    elif callback_data.startswith("pay_stars_"):
        parts = callback_data.split("_")
        amount = int(parts[2])
        duration = int(parts[3])

        stars_amount = {3: 40, 30: 144, 90: 430}.get(duration, amount)

        description = f"Подписка на канал на {duration} дней за {amount} рублей ({stars_amount} Stars)"
        product_name = f"Доступ на {duration} дней"
        payload = f"subscription_{user_id}_{duration}_{amount}"
        prices = [{"label": "Подписка", "amount": stars_amount}]

        try:
            await context.bot.send_invoice(
                chat_id=user_id,
                title=product_name,
                description=description,
                payload=payload,
                provider_token="",
                currency="XTR",
                prices=prices,
                start_parameter="pay"
            )
        except Exception as e:
            await query.message.edit_text(f"Ошибка при создании платежа: {e}")
    elif callback_data.startswith("cancel_"):
        await show_pricing(update, context)
    elif callback_data.startswith("send_screenshot_"):
        context.user_data["waiting_for_screenshot"] = True
        await query.message.edit_text("Жду скриншот")
    elif callback_data.startswith("access_3days_"):
        target_user_id = int(callback_data.split("_")[2])
        await grant_access(target_user_id, 3, context)
        update_stats(3)
        await context.bot.send_message(query.from_user.id, "Доступ на 3 дня предоставлен пользователю.")
    elif callback_data.startswith("access_1month_"):
        target_user_id = int(callback_data.split("_")[2])
        await grant_access(target_user_id, 30, context)
        update_stats(30)
        await context.bot.send_message(query.from_user.id, "Доступ на 1 месяц предоставлен пользователю.")
    elif callback_data.startswith("access_3months_"):
        target_user_id = int(callback_data.split("_")[2])
        await grant_access(target_user_id, 90, context)
        update_stats(90)
        await context.bot.send_message(query.from_user.id, "Доступ на 3 месяца предоставлен пользователю.")
    elif callback_data.startswith("block_"):
        blocked_user_id = int(callback_data.split("_")[1])
        blacklist = load_blacklist()
        block_until = datetime.now() + timedelta(days=5)
        blacklist[str(blocked_user_id)] = block_until.isoformat()
        save_blacklist(blacklist)
        await context.bot.send_message(
            blocked_user_id,
            "Вы были заблокированы на 5 дней и не можете пользоваться ботом."
        )
        await context.bot.send_message(
            query.from_user.id,
            "Вы заблокировали пользователя на 5 дней."
        )