import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
MEMORY_DIR = PROJECT_ROOT / "data" / "chats"

MAX_MESSAGES = 380


def get_memory_file(user_id: int) -> Path:
    """
    Повертає шлях до файлу пам'яті конкретного чату.
    """

    return MEMORY_DIR / f"{user_id}.json"


def load_memory(user_id: int) -> dict:
    """
    Завантажує пам'ять конкретного чату.
    """

    MEMORY_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = get_memory_file(user_id)

    if not file_path.exists():
        return {
            "user_id": user_id,
            "messages": []
        }

    try:
        with file_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

    except json.JSONDecodeError:
        return {
            "user_id": user_id,
            "messages": []
        }

    if "messages" not in data:
        data["messages"] = []

    return data


def save_memory(user_id: int, memory: dict):
    """
    Зберігає пам'ять чату.
    """

    MEMORY_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = get_memory_file(user_id)

    with file_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            memory,
            file,
            ensure_ascii=False,
            indent=4
        )


def add_message(
    user_id: int,
    role: str,
    text: str
):
    """
    Додає повідомлення в пам'ять.
    """

    memory = load_memory(user_id)

    memory["messages"].append(
        {
            "role": role,
            "text": text,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }
    )

    # залишаємо тільки останні 80
    memory["messages"] = memory["messages"][
        -MAX_MESSAGES:
    ]

    save_memory(
        user_id,
        memory
    )


def get_recent_messages(
    user_id: int
) -> list:

    memory = load_memory(user_id)

    return memory["messages"][-MAX_MESSAGES:]


def format_memory_for_ai(
    user_id: int
) -> str:

    messages = get_recent_messages(user_id)

    if not messages:
        return "Пам'яті цього чату поки немає."

    result = []

    for message in messages:

        role = message.get(
            "role",
            "unknown"
        )

        text = message.get(
            "text",
            ""
        )

        if role == "user":
            role_name = "Користувач"

        elif role == "assistant":
            role_name = "Вутька"

        else:
            role_name = role

        result.append(
            f"{role_name}: {text}"
        )

    return "\n".join(result)







if __name__ == "__main__":

    TEST_USER_ID = 123456789

    add_message(
        TEST_USER_ID,
        "user",
        "Привіт, Вутька!"
    )

    add_message(
        TEST_USER_ID,
        "assistant",
        "О, привіт 😎"
    )

    print("========== ПАМ'ЯТЬ ==========")

    print(
        format_memory_for_ai(
            TEST_USER_ID
        )
    )