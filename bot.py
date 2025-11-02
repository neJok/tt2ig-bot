import asyncio
import logging
from aiogram import Bot, Dispatcher
from app.config import settings
from app.handlers.tiktok import router as tiktok_router


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s: %(message)s")

    bot = Bot(token=settings.TG_BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(tiktok_router)

    logging.info("Bot started. Waiting for updates...")
    asyncio.run(dp.start_polling(bot, allowed_updates=["message", "edited_message"]))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, SystemExit):
        print("Bot stopped manually.")