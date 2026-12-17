# Варіння зілля та книга рецептів
from config import POTION_SLOTS, POTION_STACK
from data import INGREDIENTS, POTIONS
from inventory import add_item, free_space
from utils import read_int, format_gold


def recipe_text(recipe: dict) -> str:
    return " + ".join(f"{count}×{element}" for element, count in recipe.items())


def count_element(slots: list, element: str) -> int:
    """Скільки інгредієнтів певної стихії є в інвентарі."""
    total = 0
    for slot in slots:
        try:
            if INGREDIENTS[slot["id"]]["element"] == element:
                total += slot["count"]
        except KeyError:
            continue
    return total


def can_brew(state: dict, potion_id: int) -> bool:
    try:
        recipe = POTIONS[potion_id]["recipe"]
    except KeyError:
        return False
    for element, need in recipe.items():
        if count_element(state["ingredients"], element) < need:
            return False
    return True


def consume_element(slots: list, element: str, amount: int) -> None:
    """Забирає інгредієнти стихії (спочатку з найменших стеків)."""
    matching = [s for s in slots if INGREDIENTS[s["id"]]["element"] == element]
    matching.sort(key=lambda s: s["count"])
    for slot in matching:
        if amount == 0:
            break
        take = min(slot["count"], amount)
        slot["count"] -= take
        amount -= take
    slots[:] = [s for s in slots if s["count"] > 0]


def brew_once(state: dict, potion_id: int) -> bool:
    try:
        potion = POTIONS[potion_id]
    except KeyError:
        print("Такого зілля не існує.")
        return False

    if not can_brew(state, potion_id):
        print("Не вистачає інгредієнтів.")
        return False

    if free_space(state["potions"], potion_id, POTION_SLOTS, POTION_STACK) < 1:
        print("Немає місця в інвентарі зілля. Спершу продайте зілля (кінець дня).")
        return False

    try:
        for element, need in potion["recipe"].items():
            consume_element(state["ingredients"], element, need)
        add_item(state["potions"], potion_id, 1, POTION_SLOTS, POTION_STACK)
    except (KeyError, TypeError) as error:
        print(f"Помилка варіння: {error}")
        return False

    state["brewed"] += 1
    return True


def show_recipes(state: dict, only_available: bool = False) -> None:
    title = "РЕЦЕПТИ, ЯКІ МОЖНА ЗВАРИТИ ЗАРАЗ" if only_available else "КНИГА РЕЦЕПТІВ"
    print(f"\n{title}")
    shown = 0
    for potion_id, potion in POTIONS.items():
        available = can_brew(state, potion_id)
        if only_available and not available:
            continue
        mark = "+" if available else " "
        print(
            f"{mark} {potion_id:<4}{potion['name']:<38}"
            f"{recipe_text(potion['recipe']):<32}{format_gold(potion['price'])}"
        )
        shown += 1
    if shown == 0:
        print("  нічого")
    if not only_available:
        print("(+ означає, що зараз вистачає інгредієнтів)")


def brew_menu(state: dict) -> None:
    available = [pid for pid in POTIONS if can_brew(state, pid)]
    if not available:
        print("\nІнгредієнтів поки не вистачає на жоден рецепт.")
        print("Подивіться книгу рецептів і збирайте потрібні стихії.")
        return

    show_recipes(state, only_available=True)
    potion_id = read_int("Номер зілля (0 - назад): ", 0, len(POTIONS))
    if not potion_id:
        return
    if potion_id not in available:
        print("Цього зілля зараз зварити не можна.")
        return

    quantity = read_int("Скільки штук зварити: ", 1, 100)
    if quantity is None:
        return

    made = 0
    for _ in range(quantity):
        if not brew_once(state, potion_id):
            break
        made += 1

    if made > 0:
        print(f"Зварено: {POTIONS[potion_id]['name']} x{made}.")
