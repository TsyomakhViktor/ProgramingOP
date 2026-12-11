import json
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
MEMORY_FILE = PROJECT_ROOT / "data" / "global_memory.json"


def load_global_memory() -> dict:
    """Завантажує глобальну пам'ять."""

    MEMORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not MEMORY_FILE.exists():
        return {
            "facts": []
        }

    try:
        with MEMORY_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

    except json.JSONDecodeError:
        print("⚠️ global_memory.json пошкоджений.")
        return {
            "facts": []
        }

    if "facts" not in data:
        data["facts"] = []

    return data


def save_global_memory(memory: dict):
    """Зберігає глобальну пам'ять."""

    MEMORY_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with MEMORY_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            memory,
            file,
            ensure_ascii=False,
            indent=4
        )


def add_fact(
    fact: str,
    source_user_id: int | None = None
):
    """
    Додає факт у глобальну пам'ять.
    """

    fact = fact.strip()

    if not fact:
        return

    memory = load_global_memory()

    # Не додаємо точний дублікат
    for existing in memory["facts"]:
        if existing.get("text", "").lower() == fact.lower():
            return

    new_fact = {
        "text": fact,
        "source_user_id": source_user_id,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    memory["facts"].append(new_fact)

    save_global_memory(memory)


def get_facts() -> list:
    """Повертає всі глобальні факти."""

    memory = load_global_memory()

    return memory["facts"]


def format_global_memory_for_ai() -> str:
    """
    Перетворює глобальну пам'ять
    у текст для AI.
    """

    facts = get_facts()

    if not facts:
        return "Глобальної пам'яті поки немає."

    result = []

    for fact in facts:
        text = fact.get(
            "text",
            ""
        )

        if text:
            result.append(
                f"- {text}"
            )

    return "\n".join(result)


# ==========================================================
# ТЕСТ
# ==========================================================

if __name__ == "__main__":

    print("========== ТЕСТ ГЛОБАЛЬНОЇ ПАМ'ЯТІ ==========\n")

    add_fact(
        "Завтра пар не буде.",
        source_user_id=123456789
    )

    add_fact(
        "Марк часто повідомляє новини з групи.",
        source_user_id=123456789
    )

    print(
        format_global_memory_for_ai()
    )