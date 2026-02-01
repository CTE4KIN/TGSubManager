# Обработчики платежей

# bot/handlers/payments.py
from telegram import Update
from telegram.ext import CallbackContext
from ..utils.access import grant_access   
from ..database.db import save_stars_log, update_stats   
from ..utils.notifications import send_notification   

async def pre_checkout_query_handler(update: Update, context: CallbackContext):
    query = update.pre_checkout_query
    await query.answer(ok=True)

async def successful_payment_handler(update: Update, context: CallbackContext):
    try:
        payment = update.message.successful_payment
        payload = payment.invoice_payload
        user_id = update.message.chat.id

        print(f"Получен успешный платёж через Telegram Stars от пользователя {user_id}. Payload: {payload}")

        _, user_id_from_payload, duration_str, amount_str = payload.split("_")
        user_id_from_payload = int(user_id_from_payload)
        duration = int(duration_str)
        amount = int(amount_str)

        if user_id != user_id_from_payload:
            print(f"Несоответствие user_id: получено {user_id_from_payload}, ожидалось {user_id}")
            await update.message.reply_text("Ошибка: неверный идентификатор пользователя. Обратитесь к администратору.")
            return

        stars_amount = payment.total_amount
        save_stars_log(user_id, stars_amount, duration, amount)

        success = await grant_access(user_id, duration, context)
        if not success:
            print(f"Не удалось предоставить доступ пользователю {user_id}")
            await update.message.reply_text("Ошибка при предоставлении доступа. Обратитесь к администратору.")
            await send_notification(context.application, f"Не удалось предоставить доступ пользователю {user_id} после оплаты через Stars")
            return

        update_stats(duration)

        await update.message.reply_text(f"Оплата через Telegram Stars прошла успешно! Доступ на {duration} дней предоставлен.")
    except Exception as e:
        print(f"Ошибка в successful_payment_handler: {e}")
        await update.message.reply_text("Произошла ошибка при обработке платежа. Обратитесь к администратору.")
        await send_notification(context.application, f"Ошибка в successful_payment_handler для пользователя {user_id}: {e}")