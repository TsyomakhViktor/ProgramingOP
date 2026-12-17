# Вечірній ринок: продаж зілля
from data import POTIONS
from inventory import remove_from_slot
from utils import read_int, format_gold


def potion_price(state: dict, potion_id: int) -> int:
    return max(1, round(POTIONS[potion_id]["price"] * state["market"]))


def show_market(state: dict) -> None:
    percent = round(state["market"] * 100)
    print(f"\nВЕЧІРНІЙ РИНОК (сьогоднішні ціни: {percent}% від базових)")
    for number, slot in enumerate(state["potions"], start=1):
        potion = POTIONS[slot["id"]]
        price = potion_price(state, slot["id"])
        print(f"{number:<4}{potion['name']:<38}x{slot['count']:<4}по {format_gold(price)}")


def sell_amount(state: dict, index: int, amount: int) -> int:
    """Продає amount штук зі слота. Повертає виручку."""
    try:
        slot = state["potions"][index]
        earned = potion_price(state, slot["id"]) * amount
    except (IndexError, KeyError):
        print("Помилка: слот не знайдено.")
        return 0

    if not remove_from_slot(state["potions"], index, amount):
        return 0

    state["gold"] += earned
    state["earned"] += earned
    return earned


def sell_all(state: dict) -> int:
    total = 0
    while state["potions"]:
        slot = state["potions"][0]
        total += sell_amount(state, 0, slot["count"])
    return total


def sell_menu(state: dict) -> None:
    if not state["potions"]:
        print("\nУ вас немає зілля на продаж.")
        return

    while state["potions"]:
        show_market(state)
        print("1. Продати все")
        print("2. Продати зілля з одного слота")
        print("0. Завершити торгівлю")
        choice = input("Ваш вибір: ").strip()

        if choice == "1":
            earned = sell_all(state)
            print(f"Продано все зілля. Виручка: {format_gold(earned)}")
        elif choice == "2":
            index = read_int("Номер слота: ", 1, len(state["potions"]))
            if index is None:
                continue
            max_count = state["potions"][index - 1]["count"]
            amount = read_int(f"Скільки продати (1-{max_count}): ", 1, max_count)
            if amount is None:
                continue
            earned = sell_amount(state, index - 1, amount)
            if earned > 0:
                print(f"Продано. Виручка: {format_gold(earned)}")
        elif choice == "0":
            break
        else:
            print("Такого пункту немає.")
