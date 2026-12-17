# Універсальна робота зі слотами (і для зілля, і для інгредієнтів)
# Слот - це словник {"id": номер предмета, "count": кількість}


def free_space(slots: list, item_id: int, max_slots: int, stack_size: int) -> int:
    """Скільки штук ще можна покласти."""
    space = 0
    for slot in slots:
        if slot["id"] == item_id:
            space += stack_size - slot["count"]
    space += (max_slots - len(slots)) * stack_size
    return space


def add_item(slots: list, item_id: int, amount: int, max_slots: int, stack_size: int) -> int:
    """Додає предмет. Повертає, скільки штук НЕ влізло."""
    try:
        for slot in slots:
            if amount == 0:
                break
            if slot["id"] == item_id and slot["count"] < stack_size:
                put = min(stack_size - slot["count"], amount)
                slot["count"] += put
                amount -= put

        while amount > 0 and len(slots) < max_slots:
            put = min(stack_size, amount)
            slots.append({"id": item_id, "count": put})
            amount -= put
    except (KeyError, TypeError) as error:
        print(f"Помилка інвентаря: {error}")
    return amount


def remove_from_slot(slots: list, index: int, amount: int) -> bool:
    """Забирає amount штук зі слота з номером index (з нуля)."""
    try:
        if index < 0:
            raise IndexError
        slot = slots[index]
    except IndexError:
        print("Слота з таким номером не існує.")
        return False

    if amount <= 0 or amount > slot["count"]:
        print("Некоректна кількість.")
        return False

    slot["count"] -= amount
    if slot["count"] == 0:
        slots.pop(index)
    return True


def show_slots(slots: list, items: dict, max_slots: int, stack_size: int, title: str) -> None:
    print(f"\n{title} (слотів зайнято: {len(slots)}/{max_slots})")
    if not slots:
        print("  порожньо")
        return

    for number, slot in enumerate(slots, start=1):
        try:
            item = items[slot["id"]]
        except KeyError:
            print(f"{number:<4}[невідомий предмет] x{slot['count']}")
            continue
        extra = f"[{item['element']}]" if "element" in item else ""
        print(f"{number:<4}{item['name']:<38}{extra:<10}{slot['count']}/{stack_size}")
