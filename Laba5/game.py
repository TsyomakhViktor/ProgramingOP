# Стан гри, видача інгредієнтів, кінець дня
import random
from typing import Optional

from config import (
    START_GOLD, DAILY_INGREDIENTS, START_INGREDIENTS, DAILY_RENT, MAX_DAYS,
    GOAL_GOLD, INGREDIENT_SLOTS, INGREDIENT_STACK,
)
from data import INGREDIENTS, POTIONS
from endings import check_win
from inventory import add_item, show_slots
from market import sell_menu
from utils import format_gold


def new_game() -> dict:
    return {
        "day": 1,
        "gold": START_GOLD,
        "ingredients": [],   # слоти інгредієнтів
        "potions": [],       # слоти зілля
        "market": 1.0,       # множник цін на день
        "brewed": 0,
        "earned": 0,
    }


def show_intro() -> None:
    print("=" * 60)
    print("АЛХІМІК")
    print("=" * 60)
    print("Ви - молодий алхімік. Щоб викупити свою майстерню, треба")
    print(f"виплатити гільдії {format_gold(GOAL_GOLD)} за {MAX_DAYS} днів.")
    print(f"Щодня оренда лабораторії коштує {format_gold(DAILY_RENT)}.")
    print("Варіть зілля з інгредієнтів і продавайте їх увечері!")


def make_room(state: dict, item_id: int) -> None:
    """Інвентар інгредієнтів повний: гравець вирішує, що викинути."""
    name = INGREDIENTS[item_id]["name"]
    print(f"Інвентар інгредієнтів повний! Новий інгредієнт: {name}.")
    show_slots(state["ingredients"], INGREDIENTS, INGREDIENT_SLOTS, INGREDIENT_STACK, "ІНГРЕДІЄНТИ")
    choice = input("Номер слота, який викинути ЦІЛКОМ (Enter - викинути новий): ").strip()

    if choice == "":
        print(f"'{name}' викинуто.")
        return

    try:
        index = int(choice) - 1
        if index < 0:
            raise IndexError
        removed = state["ingredients"].pop(index)
    except (ValueError, IndexError):
        print("Некоректний слот, новий інгредієнт викинуто.")
        return

    print(f"Викинуто: {INGREDIENTS[removed['id']]['name']} x{removed['count']}.")
    add_item(state["ingredients"], item_id, 1, INGREDIENT_SLOTS, INGREDIENT_STACK)
    print(f"'{name}' додано в інвентар.")


def receive_ingredients(state: dict, amount: int) -> None:
    print(f"\nВи отримали інгредієнти ({amount} шт.):")
    for _ in range(amount):
        try:
            item_id = random.choice(list(INGREDIENTS))
            ingredient = INGREDIENTS[item_id]
        except (IndexError, KeyError) as error:
            print(f"Помилка видачі інгредієнта: {error}")
            continue

        print(f"  + {ingredient['name']} [{ingredient['element']}]")
        left = add_item(state["ingredients"], item_id, 1, INGREDIENT_SLOTS, INGREDIENT_STACK)
        if left > 0:
            make_room(state, item_id)


def start_day(state: dict) -> None:
    state["market"] = round(random.uniform(0.8, 1.2), 2)
    amount = DAILY_INGREDIENTS
    if state["day"] == 1:
        amount += START_INGREDIENTS
    receive_ingredients(state, amount)


def pay_rent(state: dict) -> bool:
    if state["gold"] < DAILY_RENT:
        return False
    state["gold"] -= DAILY_RENT
    print(f"\nОренда сплачена: -{format_gold(DAILY_RENT)}, залишилось: {format_gold(state['gold'])}")
    return True


def end_day(state: dict) -> Optional[str]:
    """Кінець дня. Повертає назву кінцівки або None, якщо гра триває."""
    sell_menu(state)

    if check_win(state):
        return "win"
    if not pay_rent(state):
        return "bankrupt"
    if state["day"] >= MAX_DAYS:
        return "timeout"

    state["day"] += 1
    print(f"\nНастає новий день - {state['day']}.")
    start_day(state)
    return None
