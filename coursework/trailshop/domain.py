"""Правила каталога магазина «Тропа». Цены в рублях."""

CATALOG = {
    "compass": {"name": "Компас Север", "price": 1200, "symbol": "◈", "category": "Навигация"},
    "flask": {"name": "Термос Рассвет", "price": 2400, "symbol": "▥", "category": "В лагере"},
    "lamp": {"name": "Фонарь Перевал", "price": 1800, "symbol": "◉", "category": "Освещение"},
    "pack": {"name": "Рюкзак Тайга", "price": 6500, "symbol": "▧", "category": "В пути"},
}


def search(query):
    return {
        key: item for key, item in CATALOG.items() if query.casefold() in item["name"].casefold()
    }


def quote(cart):
    rows = []
    for sku, quantity in cart.items():
        if sku not in CATALOG:
            raise ValueError("Товар не найден")
        if type(quantity) is not int or not 1 <= quantity <= 20:
            raise ValueError("Количество: от 1 до 20")
        rows.append(
            {
                **CATALOG[sku],
                "sku": sku,
                "quantity": quantity,
                "subtotal": CATALOG[sku]["price"] * quantity,
            }
        )
    return rows, sum(row["subtotal"] for row in rows)
