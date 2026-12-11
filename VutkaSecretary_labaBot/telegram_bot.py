import asyncio
import logging
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession
from dotenv import load_dotenv

from handlers.business_connection import router as business_connection_router
from handlers.business_message import router as business_message_router


load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN не знайдено у .env")


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


async def main() -> None:
    print("========================================")
    print("🦆 ВУТЬКА СЕКРЕТАР")
    print("========================================")
    print("🚀 Запуск Telegram Business...")
    print()

    bot = Bot(
        token=BOT_TOKEN,
        session=AiohttpSession(timeout=60),
    )
    dispatcher = Dispatcher()
    dispatcher.include_router(business_connection_router)
    dispatcher.include_router(business_message_router)

    print("✅ Вутька запущена.")
    print("👀 Очікую Telegram Business повідомлення...")

    try:
        await dispatcher.start_polling(
            bot,
            allowed_updates=[
                "business_connection",
                "business_message",
            ],
        )
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
