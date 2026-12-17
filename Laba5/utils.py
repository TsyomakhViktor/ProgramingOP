from typing import Optional


def read_int(prompt: str, minimum: int = 0, maximum: Optional[int] = None) -> Optional[int]:
    """Безпечно читає ціле число. Якщо ввели не те - повертає None."""
    try:
        value = int(input(prompt).strip())
        if value < minimum:
            raise ValueError
        if maximum is not None and value > maximum:
            raise ValueError
    except ValueError:
        text = f"Помилка: введіть ціле число від {minimum}"
        if maximum is not None:
            text += f" до {maximum}"
        print(text + ".")
        return None
    return value


format_gold = lambda value: f"{value} зол."
