# Кінцівки гри
from config import GOAL_GOLD, MAX_DAYS, DAILY_RENT
from utils import format_gold


def check_win(state: dict) -> bool:
    return state["gold"] >= GOAL_GOLD


def show_ending(kind: str, state: dict) -> None:
    print("\n" + "=" * 60)
    if kind == "win":
        print("ПЕРЕМОГА!")
        print(f"Ви зібрали {format_gold(state['gold'])} і повністю виплатили борг гільдії.")
        print("Майстерня лишається вашою, а гільдія присвоює вам титул")
        print("ВЕРХОВНОГО АЛХІМІКА. Ваші зілля славляться по всьому королівству!")
    elif kind == "bankrupt":
        print("ПОРАЗКА: БАНКРУТСТВО")
        print(f"Вам нічим заплатити за оренду ({format_gold(DAILY_RENT)}).")
        print("Лабораторію опечатали, а казани продали за борги.")
    elif kind == "timeout":
        print("ПОРАЗКА: ЧАС ВИЙШОВ")
        print(f"За {MAX_DAYS} днів ви не зібрали {format_gold(GOAL_GOLD)}.")
        print("Гільдія забирає вашу майстерню, і ви більше не алхімік.")
    print(
        f"Днів прожито: {state['day']}, зілля зварено: {state['brewed']}, "
        f"зароблено: {format_gold(state['earned'])}"
    )
    print("=" * 60)
