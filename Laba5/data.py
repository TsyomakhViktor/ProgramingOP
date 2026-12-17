# Дані гри: 204 інгредієнти та 50 видів зілля

ELEMENTS = ["вогонь", "вода", "земля", "повітря", "світло", "тінь"]

# прикметник визначає стихію інгредієнта
ADJECTIVES = [
    ("Вогняний", "вогонь"), ("Палаючий", "вогонь"),
    ("Морський", "вода"), ("Крижаний", "вода"),
    ("Кам’яний", "земля"), ("Лісовий", "земля"),
    ("Вітряний", "повітря"), ("Небесний", "повітря"),
    ("Сяючий", "світло"), ("Місячний", "світло"),
    ("Темний", "тінь"), ("Тіньовий", "тінь"),
]

# 17 основ (усі чоловічого роду, щоб збігалися закінчення)
BASES = [
    "корінь", "листок", "гриб", "кристал", "попіл", "пелюсток",
    "уламок", "мох", "плід", "шип", "пазур", "зуб",
    "нектар", "сік", "пух", "порошок", "відвар",
]

# ефект зілля, головна, друга та третя стихії рецепта
EFFECTS = [
    ("лікування", "світло", "земля", "вода"),
    ("сили", "вогонь", "земля", "тінь"),
    ("швидкості", "повітря", "вогонь", "світло"),
    ("невидимості", "тінь", "повітря", "вода"),
    ("стійкості", "земля", "вода", "світло"),
    ("мудрості", "світло", "повітря", "тінь"),
    ("удачі", "повітря", "світло", "земля"),
    ("відваги", "вогонь", "світло", "повітря"),
    ("нічного бачення", "тінь", "світло", "вогонь"),
    ("підводного дихання", "вода", "повітря", "земля"),
]

TIERS = ["Слабке", "Звичайне", "Міцне", "Потужне", "Легендарне"]


def build_ingredients() -> dict:
    result: dict = {}
    ingredient_id = 1
    for adjective, element in ADJECTIVES:
        for base in BASES:
            result[ingredient_id] = {
                "name": f"{adjective} {base}",
                "element": element,
            }
            ingredient_id += 1
    return result


def build_potions() -> dict:
    result: dict = {}
    potion_id = 1
    for effect, main, second, third in EFFECTS:
        for tier, tier_name in enumerate(TIERS, start=1):
            recipe = {main: 2}
            if tier >= 2:
                recipe[second] = 1
            if tier >= 3:
                recipe[main] = 3
            if tier >= 4:
                recipe[second] = 2
            if tier >= 5:
                recipe[third] = 1

            ingredients_needed = sum(recipe.values())
            result[potion_id] = {
                "name": f"{tier_name} зілля {effect}",
                "recipe": recipe,
                "price": ingredients_needed * 20 + tier * 5,
            }
            potion_id += 1
    return result


INGREDIENTS = build_ingredients()
POTIONS = build_potions()
