import logging

from telegram.ext import ApplicationBuilder

from bot.config import TELEGRAM_BOT_TOKEN
from bot.db import init_db
from bot.handlers import register_handlers, post_init

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


def main():
    if not TELEGRAM_BOT_TOKEN:
        print("ERROR: Configura TELEGRAM_BOT_TOKEN en el archivo .env")
        print("1. Habla con @BotFather en Telegram")
        print("2. Crea un bot con /newbot")
        print("3. Copia el token al archivo .env")
        return

    init_db()
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).post_init(post_init).build()
    register_handlers(app)

    print("Bot de finanzas iniciado. Ctrl+C para detener.")
    app.run_polling()


if __name__ == "__main__":
    main()
