import asyncio
import logging

import httpx

from aiogram import Bot
from aiogram.exceptions import TelegramNetworkError, TelegramServerError


logger = logging.getLogger(__name__)


async def safe_send_message(
    bot: Bot,
    chat_id: int,
    text: str,
    business_connection_id: str,
):
    """
    Надійна відправка повідомлення в Telegram.

    Якщо виникає тимчасова мережева помилка
    або timeout — робимо до 3 спроб.
    """

    for attempt in range(3):

        try:

            return await bot.send_message(
                chat_id=chat_id,
                text=text,
                business_connection_id=business_connection_id,
            )

        except (TelegramNetworkError, TelegramServerError) as error:

            if attempt == 2:
                raise

            wait_time = 2 ** attempt

            logger.warning(
                "🌐 Помилка мережі Telegram: %s. "
                "Спроба %s/3. Повтор через %s с.",
                error,
                attempt + 1,
                wait_time,
            )

            await asyncio.sleep(wait_time)


# ==========================================================
# НАДІЙНЕ ЗАВАНТАЖЕННЯ ФОТО
# ==========================================================

async def download_photo_with_retry(
    bot: Bot,
    file_id,
    attempts=3,
    read_timeout_seconds=45,
    mime_type="image/jpeg",
    log_label="Фото"
):
    """
    Надійно завантажує фото з Telegram.

    Для самого файлу використовуємо окремий httpx-запит зі streaming:
    якщо Telegram повернув 200 OK, але перестав віддавати тіло файлу,
    read timeout перериває зависання і запускає повторну спробу.
    """

    for attempt in range(attempts):
        try:
            logger.info("📸 [%s] Крок 1/4: запитую file_path у Telegram...", log_label)
            telegram_file = await asyncio.wait_for(
                bot.get_file(file_id),
                timeout=20,
            )
            file_path = telegram_file.file_path

            if not file_path:
                raise RuntimeError("Telegram не повернув file_path")

            logger.info("📸 [%s] Крок 2/4: file_path отримано.", log_label)

            if file_path.startswith(("http://", "https://")):
                download_url = file_path
            else:
                download_url = (
                    f"https://api.telegram.org/file/bot{bot.token}/"
                    f"{file_path}"
                )

            timeout = httpx.Timeout(
                connect=15.0,
                read=read_timeout_seconds,
                write=30.0,
                pool=10.0,
            )

            data = bytearray()

            logger.info("📸 [%s] Крок 3/4: починаю завантаження тіла файлу...", log_label)

            async with httpx.AsyncClient(
                timeout=timeout,
                follow_redirects=True,
            ) as client:
                async with client.stream("GET", download_url) as response:
                    response.raise_for_status()

                    async for chunk in response.aiter_bytes(64 * 1024):
                        data.extend(chunk)

            if not data:
                raise RuntimeError("Telegram повернув порожній файл")

            logger.info(
                "📸 [%s] Крок 4/4: файл повністю завантажено (%s bytes).",
                log_label,
                len(data),
            )

            logger.info(
                "📸 %s завантажено: %s bytes, спроба %s/%s.",
                log_label,
                len(data),
                attempt + 1,
                attempts,
            )
            return bytes(data), mime_type

        except asyncio.TimeoutError as error:
            if attempt == attempts - 1:
                logger.warning(
                    "📸 [%s] Загальний timeout завантаження після %s спроб.",
                    log_label, attempts,
                )
                return None, None
            wait_time = 2 ** attempt
            logger.warning(
                "📸 [%s] Timeout. Спроба %s/%s. Повтор через %s с.",
                log_label, attempt + 1, attempts, wait_time,
            )
            await asyncio.sleep(wait_time)

        except (
            TelegramNetworkError,
            TelegramServerError,
            httpx.TimeoutException,
            httpx.NetworkError,
        ) as error:
            if attempt == attempts - 1:
                logger.warning(
                    "📸 Не вдалося завантажити фото після %s спроб: %s",
                    attempts,
                    error,
                )
                return None, None

            wait_time = 2 ** attempt
            logger.warning(
                "📸 Фото зависло/мережева помилка. "
                "Спроба %s/%s. Повтор через %s с.",
                attempt + 1,
                attempts,
                wait_time,
            )
            await asyncio.sleep(wait_time)

        except Exception as error:
            if attempt == attempts - 1:
                logger.exception(
                    "📸 Помилка завантаження фото після %s спроб: %s",
                    attempts,
                    error,
                )
                return None, None

            wait_time = 2 ** attempt
            logger.warning(
                "📸 Помилка завантаження фото. "
                "Спроба %s/%s. Повтор через %s с.",
                attempt + 1,
                attempts,
                wait_time,
            )
            await asyncio.sleep(wait_time)

    return None, None