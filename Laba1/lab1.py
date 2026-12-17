print('hello world')


#int - ціле число
age = 17
#float - число з комою
height = 1.78
#str - рядок
city = 'Lutsk'
#bool - так/ні
is_student = True
#list - список, можна змінювати
marks = [10, 8, 12, 9]
#tuple - кортеж, не можна змінювати
date = (17, 12, 2026)
#dict - словник (ключ: значення)
person = {'name': 'Ivan', 'course': 1}
#set - множина, значення не повторюються
digits = {3, 7, 1, 9, 5}

print(age)
print(type(age))
print(height)
print(type(height))
print(city)
print(type(city))
print(is_student)
print(type(is_student))
print(marks)
print(type(marks))
print(date)
print(type(date))
print(person)
print(type(person))
print(digits)
print(type(digits))


#Оператори
a = 15
b = 4

#арифметичні
print("сума:", a + b)
print("різниця:", a - b)
print("добуток:", a * b)
print("частка:", a / b)
print("ціла частина від ділення:", a // b)
print("остача:", a % b)
print("степінь:", a ** b)

#порівняння
print("a == b:", a == b)
print("a != b:", a != b)
print("a > b:", a > b)
print("a < b:", a < b)
print("a >= b:", a >= b)
print("a <= b:", a <= b)

#логічні
print("and:", a > 10 and b > 10)
print("or:", a > 10 or b > 10)
print("not:", not is_student)

#присвоєння
#a = a + 5 тож саме що += 
a += 5
print("a += 5:", a)
a -= 2
print("a -= 2:", a)
a *= 3
print("a *= 3:", a)
a //= 4
print("a //= 4:", a)

#належності
print("10 in marks:", 10 in marks)
print("5 not in marks:", 5 not in marks)