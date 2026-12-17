#база даних
passwords = {
    "Ivan":{
        "password": "1111",
        "grades": [12, 10, 7, 4, 9, 11, 2]
    },
    "Vlad":{
        "password": "2222",
        "grades": [5, 6, 2, 8, 4, 12, 1]
    },
    "Tetyana":{
        "password": "3333",
        "grades": [9, 10, 11, 12, 8, 7, 6]
    },
    "Dmytro":{
        "password": "4444",
        "grades": [3, 5, 7, 9, 11, 12, 10]
    }
}

print("Вхід в систему")
login = input("Введіть логін: ")
password = input("Введіть пароль: ")

user = passwords.get(login)

if user is None or user["password"] != password:
    print("Невірний логін або пароль.")
else:
    grades = user["grades"]

    print(f"\nВітаємо, {login}!")
    print("Ваші оцінки:", grades)

    satisfactory = [g for g in grades if 5 <= g <= 12]
    unsatisfactory = [g for g in grades if 1 <= g <= 4]

    print(f"\nЗадовільних оцінок (5-12): {len(satisfactory)}")
    print(f"Незадовільних оцінок (1-4): {len(unsatisfactory)}")
