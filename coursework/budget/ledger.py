"""Учёт расходов в целых копейках, без ошибок двоичной арифметики."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    category: str
    cents: int

    def __post_init__(self):
        if not self.category.strip():
            raise ValueError("category is required")
        if type(self.cents) is not int:
            raise TypeError("amount must be integer cents")
        if self.cents <= 0:
            raise ValueError("amount must be positive")


def summarize(entries: list[Entry], limit: int) -> dict:
    if type(limit) is not int or limit < 0:
        raise ValueError("limit must be nonnegative integer cents")
    categories = {}
    for entry in entries:
        key = entry.category.strip().casefold()
        categories[key] = categories.get(key, 0) + entry.cents
    spent = sum(categories.values())
    if spent > limit:
        state = "over"
    elif spent == limit:
        state = "exact"
    else:
        state = "within"
    return {"categories": categories, "spent": spent, "remaining": limit - spent, "state": state}
