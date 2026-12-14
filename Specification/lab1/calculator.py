def add(a, b):
    """Сложение двух чисел."""
    return a + b


def subtract(a, b):
    """Вычитание двух чисел."""
    return a - b


def multiply(a, b):
    """Умножение двух чисел."""
    return a * b


def divide(a, b):
    """Деление двух чисел."""
    if b == 0:
        raise ValueError("Деление на ноль невозможно")
    return a / b


def calculate(a, b, operation):
    """Выполнение математической операции."""
    if operation == "+":
        return add(a, b)
    elif operation == "-":
        return subtract(a, b)
    elif operation == "*":
        return multiply(a, b)
    elif operation == "/":
        return divide(a, b)
    else:
        raise ValueError("Неизвестная операция")


def main():
    print("КАЛЬКУЛЯТОР")
    print("Доступные операции: +, -, *, /")

    try:
        first = float(input("Введите первое число: "))
        operation = input("Введите операцию: ")
        second = float(input("Введите второе число: "))

        result = calculate(first, second, operation)
        print("Результат:", result)

    except ValueError as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
