from decorator import values_to_list
from functions import get_student

# Застосовуємо декоратор
get_student = values_to_list(get_student)

# Викликаємо функцію
result = get_student()

print("Результат:", result)
print("Тип даних:", type(result))
