# Головний файл. Запуск: python main.py
from config import (
    MAX_DAYS, GOAL_GOLD, INGREDIENT_SLOTS, INGREDIENT_STACK, POTION_SLOTS, POTION_STACK,
)
from alchemy import brew_menu, show_recipes
from data import INGREDIENTS, POTIONS
from endings import show_ending
from game import new_game, show_intro, start_day, end_day
from inventory import show_slots, remove_from_slot
from utils import read_int, format_gold


def ask() -> str:
    print("\nМЕНЮ АЛХІМІКА")
    print("1. Переглянути інгредієнти")
    print("2. Переглянути зілля")
    print("3. Книга рецептів")
    print("4. Зварити зілля")
    print("5. Викинути інгредієнти")
    print("6. Завершити день (продати зілля)")
    print("0. Вийти з гри")
    choice = input("Введіть номер дії: ")
    return choice.strip()


def show_status(state: dict) -> None:
    print(
        f"\n--- День {state['day']}/{MAX_DAYS} | Золото: {format_gold(state['gold'])} "
        f"| Мета: {format_gold(GOAL_GOLD)} ---"
    )


def throw_away(state: dict) -> None:
    slots = state["ingredients"]
    if not slots:
        print("\nІнгредієнтів немає.")
        return

    show_slots(slots, INGREDIENTS, INGREDIENT_SLOTS, INGREDIENT_STACK, "ІНГРЕДІЄНТИ")
    index = read_int("Номер слота (0 - назад): ", 0, len(slots))
    if not index:
        return

    amount = read_int(f"Скільки викинути (1-{slots[index - 1]['count']}): ", 1, slots[index - 1]["count"])
    if amount is None:
        return

    if remove_from_slot(slots, index - 1, amount):
        print("Викинуто.")


def main() -> None:
    state = new_game()
    show_intro()
    start_day(state)

    while True:
        show_status(state)
        try:
            choice = ask()

            if choice == "1":
                show_slots(state["ingredients"], INGREDIENTS, INGREDIENT_SLOTS, INGREDIENT_STACK, "ІНГРЕДІЄНТИ")
            elif choice == "2":
                show_slots(state["potions"], POTIONS, POTION_SLOTS, POTION_STACK, "ЗІЛЛЯ")
            elif choice == "3":
                show_recipes(state)
            elif choice == "4":
                brew_menu(state)
            elif choice == "5":
                throw_away(state)
            elif choice == "6":
                result = end_day(state)
                if result is not None:
                    show_ending(result, state)
                    break
            elif choice == "0":
                print("До побачення!")
                break
            else:
                print("Такого пункту меню немає, спробуйте ще раз.")
        except (KeyboardInterrupt, EOFError):
            print("\nГру перервано.")
            break
        except Exception as error:
            print(f"Непередбачена помилка: {error}")


if __name__ == "__main__":
    main()
