# Обработчик сообщений (handle_message)

# bot/handlers/messages.py
from telegram import Update
from telegram.ext import CallbackContext
from ..config import ADMIN_IDS  
from ..database.db import load_users, is_user_blocked 
from ..utils.rates import convert_rub_to_usdt 
from ..keyboards.inline import get_admin_screenshot_keyboard, get_payment_instructions_keyboard, get_payment_methods_keyboard, get_pricing_keyboard



async def handle_message(update: Update, context: CallbackContext):
    message = update.message
    if message is None:
        return

    user = message.from_user
    user_id = user.id

    if is_user_blocked(user_id):
        await message.reply_text("Вы заблокированы и не можете пользоваться ботом.")
        return

    username = user.username if user.username else "Не указан"

    is_waiting_for_screenshot = context.user_data.get("waiting_for_screenshot", False)
    is_waiting_for_broadcast = context.user_data.get("waiting_for_broadcast", False)

    if is_waiting_for_broadcast and user_id in ADMIN_IDS:
        broadcast_message = message.text
        users = load_users()
        success_count = 0
        fail_count = 0

        for target_user_id in users:
            try:
                await context.bot.send_message(
                    chat_id=int(target_user_id),
                    text=broadcast_message
                )
                success_count += 1
            except Exception as e:
                print(f"Не удалось отправить сообщение пользователю {target_user_id}: {e}")
                fail_count += 1

        await message.reply_text(
            f"Рассылка завершена!\n"
            f"Успешно отправлено: {success_count} пользователям\n"
            f"Не удалось отправить: {fail_count} пользователям"
        )
        context.user_data["waiting_for_broadcast"] = False
    elif is_waiting_for_screenshot:
        if message.photo and not message.caption:
            photo = message.photo[-1]
            usdt_3days = convert_rub_to_usdt(69)
            usdt_1month = convert_rub_to_usdt(249)
            usdt_3months = convert_rub_to_usdt(749)
            reply_markup = get_admin_screenshot_keyboard(user_id, usdt_3days, usdt_1month, usdt_3months)
            for admin_id in ADMIN_IDS:
                await context.bot.send_photo(
                    chat_id=admin_id,
                    photo=photo.file_id,
                    caption=f"Изображение от пользователя:\nID: {user_id}\nUsername: @{username}",
                    reply_markup=reply_markup
                )
            await message.reply_text(
                "❤️ Спасибо за твой вклад в наш проект!\n\n"
                "👤 Менеджер проверит твою заявку и отправит тебе ссылку приглашение\n\n"
                "👁 Обычно время рассмотрения заявки не превышает 1 часа"
            )
            context.user_data["waiting_for_screenshot"] = False
        else:
            await message.reply_text("Отправьте только изображение без текста вообще")
    else:
        await message.reply_text("Отправьте только изображение без текста вообще")

async def show_pricing(update: Update, context: CallbackContext):
    user_id = update.message.from_user.id if update.message else update.callback_query.from_user.id

    if is_user_blocked(user_id):
        text = "Вы заблокированы и не можете пользоваться ботом."
        if update.message:
            await update.message.reply_text(text)
        else:
            await update.callback_query.message.edit_text(text)
        return

    reply_markup = get_pricing_keyboard()
    if update.message:
        await update.message.reply_text("Выберите тариф:", reply_markup=reply_markup)
    else:
        await update.callback_query.message.edit_text("Выберите тариф:", reply_markup=reply_markup)

async def show_payment_methods(message, amount: int, duration: int, context: CallbackContext):
    reply_markup = get_payment_methods_keyboard(amount, duration)
    await message.edit_text("Выберите способ оплаты:", reply_markup=reply_markup)

async def send_payment_instructions(message, amount: int, duration: int, payment_method: str, context: CallbackContext):
    reply_markup = get_payment_instructions_keyboard()

    if payment_method == "rfcards":
        message_text = (
            f"Отлично! Ты почти у цели!\n"
            f"Осталось совершить перевод с суммой {amount} рублей и отправить чек в формате скриншота боту только после оплаты\n\n"
            "Реквизиты для оплаты в рублях:\n\n"
            "📱ВАШ КОШЕЛЕКn"              #тут вставьте свой адрес
            "‼️ОЗОН БАНК‼️\n\n"
            "Сделайте скриншот с информацией об успешном переводе, нажмите кнопку “Отправить скриншот” и отправьте его сюда в чат с ботом"
        )
    elif payment_method == "trc20":
        usdt_amount = convert_rub_to_usdt(amount)
        message_text = (
            f"Отлично! Ты почти у цели!\n"
            f"Осталось совершить перевод на сумму {amount}₽ или {usdt_amount} USDT и отправить чек в формате скриншота боту.\n\n"
            "Реквизиты для оплаты в криптовалюте:\n\n"
            "📱TRC20 ВАШКошелек\n\n"          #тут вставьте свой адрес
            "⚠️Отправляйте только USDT TRC20 на этот адрес. Другие активы могут не дойти и будут безвозвратно утрачены.\n\n"
            "Сделайте скриншот с информацией об успешном переводе, нажмите кнопку “Отправить скриншот” и отправьте его сюда в чат с ботом"
        )
    else:
        message_text = "Ошибка: неизвестный способ оплаты."

    await message.edit_text(text=message_text, reply_markup=reply_markup)