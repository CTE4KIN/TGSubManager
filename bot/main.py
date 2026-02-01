# Точка входа

# bot/main.py
import asyncio
import signal
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, CallbackQueryHandler, PreCheckoutQueryHandler, filters
from .config import TOKEN  
from .handlers.commands import start, broadcast, show_nomoney_stats_cmd, show_stats_cmd, price  
from .handlers.messages import handle_message
from .handlers.callbacks import button_callback
from .handlers.payments import pre_checkout_query_handler, successful_payment_handler
from .utils.checks import check_subscriptions, check_reminders
from .utils.rates import update_usdt_rate
from .utils.notifications import send_notification, send_notification_http
from .utils.access import client as telethon_client

stop_polling = False

def signal_handler(sig, frame, application):
    global stop_polling
    print("\nПолучен сигнал остановки (Ctrl+C), останавливаем бота...")
    stop_polling = True
    application.stop_running()

def main():
    application = Application.builder().token(TOKEN).build()

    # Хэндлеры
    application.add_handler(MessageHandler(~filters.COMMAND & filters.UpdateType.MESSAGE & ~filters.SUCCESSFUL_PAYMENT, handle_message))
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("price", price))
    application.add_handler(CommandHandler("ras", broadcast))
    application.add_handler(CommandHandler("NoMoney", show_nomoney_stats_cmd))
    application.add_handler(CommandHandler("stat", show_stats_cmd))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(PreCheckoutQueryHandler(pre_checkout_query_handler))
    application.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, successful_payment_handler))

    # Job queue
    application.job_queue.run_repeating(check_subscriptions, interval=3600, first=10)
    application.job_queue.run_repeating(check_reminders, interval=600, first=10)
    application.job_queue.run_repeating(update_usdt_rate, interval=3600, first=10)

    signal.signal(signal.SIGINT, lambda sig, frame: signal_handler(sig, frame, application))

    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(send_notification(application, "Бот запущен! 🚀"))
        print("Начинаем polling...")
        application.run_polling()
    except KeyboardInterrupt:
        print("Остановка бота...")
        try:
            loop.run_until_complete(send_notification(application, "Бот выключен. 🛑"))
        except Exception as e:
            print(f"Не удалось отправить уведомление асинхронно: {e}")
    except Exception as e:
        print(f"Ошибка при запуске бота: {e}")
    finally:
        try:
            loop.run_until_complete(telethon_client.disconnect())
        except Exception as e:
            print(f"Ошибка при закрытии клиента Telethon: {e}")
        
        if stop_polling:
            send_notification_http("Бот выключен. 🛑")
        
        print("Бот полностью остановлен.")

if __name__ == '__main__':
    main()