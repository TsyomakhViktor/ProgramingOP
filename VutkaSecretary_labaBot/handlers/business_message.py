import asyncio
import logging
import os
import re

from aiogram import Bot, Router
from aiogram.types import Message
from dotenv import load_dotenv

from ai import analyze_message
from contacts import ensure_contact, format_contact_info
from global_memory import add_fact, format_global_memory_for_ai
from memory import add_message, format_memory_for_ai
from handlers.telegram_utils import download_photo_with_retry, safe_send_message


load_dotenv()

logger = logging.getLogger(__name__)
router = Router(name="business_messages")
# Telegram ID власника (задається в .env). Для нього Вутька мовчить,
# поки її не покличуть. Якщо не задано — особливої поведінки немає.
_owner_raw = os.getenv("OWNER_USER_ID", "").strip()
OWNER_USER_ID = int(_owner_raw) if _owner_raw.isdigit() else None


async def handle_business_message(
    message: Message,
    bot: Bot,
):
    """
    Обробляє повідомлення, яке прийшло
    через Telegram Business Connection.
    """

    # ------------------------------------------------------
    # Дані повідомлення
    # ------------------------------------------------------

    text = message.text or message.caption or ""

    # ------------------------------------------------------
    # REPLY-КОНТЕКСТ
    # ------------------------------------------------------
    # Якщо Віктор натиснув "Відповісти" на чиєсь повідомлення,
    # Telegram передає його як reply_to_message. Передаємо цей
    # контекст Вутьці, щоб вона бачила, на що саме він відповідає.
    replied_message = getattr(message, "reply_to_message", None)
    reply_context = ""
    reply_image_bytes = None
    reply_image_mime_type = None

    if replied_message is not None:
        replied_text = (
            replied_message.text
            or replied_message.caption
            or ""
        )

        replied_user = getattr(replied_message, "from_user", None)
        replied_name = ""
        if replied_user is not None:
            replied_name = (
                replied_user.full_name
                or replied_user.first_name
                or "Невідомий"
            )

        reply_context = (
            f"\n\n[REPLY — Віктор відповідає на повідомлення "
            f"від {replied_name}]\n"
            f"{replied_text or '[Повідомлення без тексту]'}"
        )

        # Якщо Віктор відповів на фото, завантажуємо і його теж.
        # Навіть якщо фото не завантажиться, текст Reply все одно
        # продовжить оброблятися.
        replied_photos = getattr(replied_message, "photo", None)
        if replied_photos:
            reply_image_bytes, reply_image_mime_type = (
                await download_photo_with_retry(
                    bot,
                    replied_photos[-1].file_id,
                )
            )

            if reply_image_bytes is not None:
                logger.info(
                    "↩️ Reply містить фотографію (%s bytes).",
                    len(reply_image_bytes),
                )
            else:
                logger.warning(
                    "↩️ Фото з Reply не завантажилось, "
                    "але текст Reply буде передано Вутьці."
                )

        logger.info("↩️ Виявлено Reply-контекст: %s", reply_context.strip())

    # Якщо людина прямо звертається до Вутьки, наприклад:
    # "Вутька, подивись це" / "Вутьку, ану розберись" —
    # передаємо це AI як прямий виклик.
    vutka_called = bool(
        re.search(
            r"(?<![\wА-Яа-яІіЇїЄєҐґ])вутьк(?:а|у|о|и|і|е)?(?![\wА-Яа-яІіЇїЄєҐґ])",
            text,
            re.IGNORECASE,
        )
    )

    image_bytes = None
    image_mime_type = None
    sticker_info = ""

    # ------------------------------------------------------
    # СТІКЕР
    # ------------------------------------------------------
    # Статичні стікери Telegram зберігаються як WEBP і їх можна
    # напряму передати Gemini як зображення.
    # Для animated/video sticker беремо thumbnail, бо .tgs/.webm
    # не є звичайним зображенням для нашого vision-вхідного формату.
    if message.sticker:
        sticker = message.sticker
        sticker_info = (
            "\n[КОРИСТУВАЧ НАДІСЛАВ СТІКЕР]"
            f"\nEmoji: {sticker.emoji or '[немає]'}"
            f"\nНабір: {sticker.set_name or '[невідомий]'}"
        )

        if sticker.is_animated or sticker.is_video:
            sticker_image = getattr(sticker, "thumbnail", None)
            if sticker_image is not None:
                image_bytes, image_mime_type = await download_photo_with_retry(
                    bot,
                    sticker_image.file_id,
                    mime_type="image/jpeg",
                    log_label="Прев'ю стікера",
                )
            else:
                logger.warning(
                    "🩹 Для animated/video стікера Telegram не дав thumbnail."
                )
        else:
            image_bytes, image_mime_type = await download_photo_with_retry(
                bot,
                sticker.file_id,
                mime_type="image/webp",
                log_label="Стікер",
            )

        if image_bytes is not None:
            logger.info(
                "🧩 Отримано стікер: emoji=%s, animated=%s, video=%s.",
                sticker.emoji or "[немає]",
                sticker.is_animated,
                sticker.is_video,
            )
        else:
            logger.warning(
                "🧩 Стікер не завантажився. Продовжую обробку повідомлення."
            )

    if message.photo:
        # Фото може тимчасово не скачатися через мережевий timeout.
        # Робимо кілька спроб, але НЕ перериваємо повідомлення, якщо
        # воно також містить текст.
        image_bytes, image_mime_type = await download_photo_with_retry(
            bot,
            message.photo[-1].file_id,
        )

        if image_bytes is not None:
            logger.info(
                "📸 Отримано фотографію (%s bytes).",
                len(image_bytes),
            )
        else:
            logger.warning(
                "📸 Фото не завантажилось. "
                "Продовжую обробку тексту повідомлення."
            )

    if not text and image_bytes is None and not message.sticker:
        logger.info(
            "Пропущено повідомлення без тексту, фото та стікера."
        )
        return

    chat = message.chat
    user = message.from_user

    business_connection_id = (
        message.business_connection_id
    )

    # ------------------------------------------------------
    # Перевірки
    # ------------------------------------------------------

    if user is None:

        logger.warning(
            "Не вдалося визначити відправника."
        )

        return

    if not business_connection_id:

        logger.warning(
            "У повідомлення немає business_connection_id."
        )

        return

    user_id = user.id

    name = (
        user.full_name
        or user.first_name
        or ""
    )

    username = user.username or ""

    chat_id = chat.id

    # ------------------------------------------------------
    # ЛОГ
    # ------------------------------------------------------

    print("\n" + "=" * 60)
    print("📨 НОВЕ TELEGRAM BUSINESS ПОВІДОМЛЕННЯ")
    print("=" * 60)

    print(f"👤 Ім'я: {name}")

    print(f"🆔 ID: {user_id}")

    print(
        f"🔗 Username: @{username}"
        if username
        else "🔗 Username: немає"
    )

    print(f"💬 Chat ID: {chat_id}")

    print(
        f"🏢 Business ID: {business_connection_id}"
    )

    print(f"📝 Повідомлення: {text or ('[Стікер]' if message.sticker else '[Фото без тексту]')}")
    if sticker_info:
        print("🧩 Стікер: так")
    print(f"📣 Вутьку покликали: {'так' if vutka_called else 'ні'}")
    print(f"↩️ Reply: {'так' if replied_message is not None else 'ні'}")

    # Для Віктора Вутька не втручається у звичайні повідомлення.
    # Іншим контактам вона працює як звичайний автовідповідач.
    if OWNER_USER_ID is not None and user_id == OWNER_USER_ID and not vutka_called:
        print("🔕 Це Віктор, але Вутьку не покликали — мовчу.")
        return

    # ======================================================
    # 1. СТВОРЮЄМО / ОНОВЛЮЄМО КОНТАКТ
    # ======================================================

    ensure_contact(
        user_id=user_id,
        name=name,
        username=username,
    )

    # ======================================================
    # 2. ІНФОРМАЦІЯ ПРО КОНТАКТ
    # ======================================================

    contact_info = format_contact_info(
        user_id
    )

    # ======================================================
    # 3. ІСТОРІЯ ЧАТУ
    # ======================================================

    chat_memory = format_memory_for_ai(
        user_id
    )

    # ======================================================
    # 4. ГЛОБАЛЬНА ПАМ'ЯТЬ
    # ======================================================

    global_memory = format_global_memory_for_ai()

    # ======================================================
    # 5. ЗАПИСУЄМО ВХІДНЕ ПОВІДОМЛЕННЯ
    # ======================================================

    add_message(
        user_id=user_id,
        role="user",
        text=(text or ("[Стікер]" if message.sticker else "[Фото]")) + reply_context,
    )

    # ======================================================
    # 6. AI
    # ======================================================

    try:

        logger.info("🤖 [AI] Крок 1/3: передаю дані Вутьці...")

        result = await asyncio.wait_for(
            asyncio.to_thread(
                analyze_message,
                message=(text or "") + sticker_info + reply_context,
                contact_info=contact_info,
                chat_memory=chat_memory,
                global_memory=global_memory,
                image_bytes=image_bytes or reply_image_bytes,
                image_mime_type=image_mime_type or reply_image_mime_type,
                vutka_called=vutka_called,
            ),
            timeout=90,
        )

        logger.info("🤖 [AI] Крок 2/3: Gemini повернув відповідь.")

    except asyncio.TimeoutError:

        logger.error("🤖 [AI] ⏱️ Gemini не відповів за 90 секунд. Обробку цього повідомлення завершено.")
        return

    except Exception as error:

        logger.exception(
            "Помилка Gemini: %s",
            error,
        )

        return

    # ======================================================
    # 7. ПОКАЗУЄМО РІШЕННЯ
    # ======================================================

    print("\n🤖 ВУТЬКА")

    print(
        f"Дія: {result.action}"
    )

    print(
        f"Важливість: {result.priority}"
    )

    print(
        f"Причина: {result.reason}"
    )

    # ======================================================
    # 8. IGNORE
    # ======================================================

    if result.action == "ignore":

        print(
            "🚫 Вутька вирішила не відповідати."
        )

        return

    # ======================================================
    # 9. REPLY
    # ======================================================

    if not result.text:

        print(
            "⚠️ AI вибрав reply, "
            "але не дав текст."
        )

        return

    # ======================================================
    # 10. ВІДПРАВЛЯЄМО ВІД ІМЕНІ BUSINESS-АПАРТА
    # ======================================================

    try:

        logger.info("🤖 [AI] Крок 3/3: надсилаю відповідь у Telegram...")

        await safe_send_message(
            bot=bot,
            chat_id=chat_id,
            text=result.text,
            business_connection_id=business_connection_id,
        )

    except Exception as error:

        logger.exception(
            "Помилка відправки Telegram "
            "після 3 спроб: %s",
            error,
        )

        return

    # ======================================================
    # 11. ЗАПИСУЄМО ВІДПОВІДЬ У ПАМ'ЯТЬ
    # ======================================================

    add_message(
        user_id=user_id,
        role="assistant",
        text=result.text,
    )

    # ======================================================
    # 12. ЗАПИСУЄМО НОВІ ФАКТИ
    # ======================================================

    if result.memory_updates:

        print("\n🧠 Нові факти:")

        for fact in result.memory_updates:

            print(
                f"  + {fact}"
            )

            add_fact(
                fact=fact,
                source_user_id=user_id,
            )

    # ======================================================
    # 13. ФІНАЛЬНИЙ ЛОГ
    # ======================================================

    print(
        f"\n💬 Відповідь: {result.text}"
    )

    print(
        "✅ Відповідь відправлена."
    )

router.observers["business_message"].register(handle_business_message)
