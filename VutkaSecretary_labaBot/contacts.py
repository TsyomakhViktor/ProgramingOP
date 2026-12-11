import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
CONTACTS_FILE = PROJECT_ROOT / "data" / "contacts.json"


def load_contacts() -> dict:
    """Завантажує всі контакти."""

    CONTACTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not CONTACTS_FILE.exists():
        return {}

    try:
        with CONTACTS_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    except json.JSONDecodeError:
        print("⚠️ contacts.json пошкоджений. Створюємо нову базу.")
        return {}


def save_contacts(contacts: dict):
    """Зберігає всі контакти."""

    CONTACTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with CONTACTS_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            contacts,
            file,
            ensure_ascii=False,
            indent=4
        )


def ensure_contact(
    user_id: int,
    name: str = "",
    username: str = ""
) -> dict:
    """
    Перевіряє, чи існує контакт.

    Якщо існує:
        повертає його.

    Якщо немає:
        автоматично створює.
    """

    contacts = load_contacts()

    user_id = str(user_id)

    # ==========================================
    # КОНТАКТ ВЖЕ ІСНУЄ
    # ==========================================

    if user_id in contacts:

        contact = contacts[user_id]

        # Автоматично оновлюємо тільки
        # Telegram-дані.
        #
        # Ручні поля Віктора НЕ чіпаємо.

        if name:
            contact["name"] = name

        if username:
            contact["username"] = username

        contacts[user_id] = contact

        save_contacts(contacts)

        return contact

    # ==========================================
    # НОВИЙ КОНТАКТ
    # ==========================================

    contact = {
        "id": int(user_id),

        "name": name,
        "username": username,

        "relation": "",
        "description": "",
        "style": "",

        "facts": []
    }

    contacts[user_id] = contact

    save_contacts(contacts)

    print(
        f"🆕 Новий контакт додано: "
        f"{name or 'Без імені'} "
        f"(ID: {user_id})"
    )

    return contact


def get_contact(user_id: int) -> dict | None:
    """Повертає контакт за Telegram ID."""

    contacts = load_contacts()

    return contacts.get(str(user_id))


def format_contact_info(user_id: int) -> str:
    """
    Перетворює інформацію про контакт
    у текст для AI.
    """

    contact = get_contact(user_id)

    if not contact:
        return "Контакт не знайдений у базі."

    name = contact.get(
        "name",
        "Невідомо"
    )

    username = contact.get(
        "username",
        ""
    )

    relation = contact.get(
        "relation",
        ""
    )

    description = contact.get(
        "description",
        ""
    )

    style = contact.get(
        "style",
        ""
    )

    facts = contact.get(
        "facts",
        []
    )

    facts_text = "\n".join(
        f"- {fact}"
        for fact in facts
    )

    return f"""
ID: {contact.get("id")}

Ім'я: {name}

Username: @{username if username else "немає"}

Відносини з Віктором:
{relation if relation else "Не визначені"}

Опис:
{description if description else "Немає інформації"}

Стиль спілкування:
{style if style else "Не визначений"}

Відомі факти:
{facts_text if facts_text else "Немає"}
""".strip()


# ==========================================================
# ТЕСТ
# ==========================================================

if __name__ == "__main__":

    print("========== ТЕСТ КОНТАКТІВ ==========\n")

    # Імітуємо людину, яка написала вперше
    contact = ensure_contact(
        user_id=123456789,
        name="Марк",
        username="mark_new"
    )

    print("\nКонтакт:")
    print(contact)

    print("\nІнформація для AI:")
    print(
        format_contact_info(123456789)
    )