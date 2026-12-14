import math

import pytest

from coursework.delivery.tariff import calculate_delivery_cost as cost

# Независимые ожидаемые значения, границы проверяются с обеих сторон.
CASES = [
    (0, 0, False, 200),
    (1, 4.99, False, 200),
    (2500, 5, False, 200),
    (2500, 5.01, False, 500),
    (2500, 19.99, False, 500),
    (2500, 20, False, 500),
    (2500, 20.01, False, 500.3),
    (2500, 21, False, 530),
    (4999.99, 40, False, 1100),
    (5000, 40, False, 0),
    (5000.01, 40, False, 0),
    (5000, 0, True, 0),
    (10, 0, True, 100),
    (10, 5, True, 100),
    (10, 5.01, True, 250),
    (10, 20, True, 250),
    (10, 21, True, 265),
    (6000, 80, True, 0),
]


@pytest.mark.parametrize(
    "amount,distance,premium,expected", CASES, ids=[f"DL-{n:02}" for n in range(1, len(CASES) + 1)]
)
def test_tariff_table(amount, distance, premium, expected):
    assert cost(amount, distance, premium) == pytest.approx(expected)


@pytest.mark.parametrize("amount,distance", [(-0.01, 0), (0, -0.01), (-1, -1), (6000, -1)])
def test_invalid_before_free_threshold(amount, distance):
    with pytest.raises(ValueError):
        cost(amount, distance, False)


@pytest.mark.parametrize("distance", [0, 5.001, 20, 200])
def test_discount_relation(distance):
    assert cost(300, distance, True) == cost(300, distance, False) / 2


def test_characterize_nonfinite_input():
    # Ограничение исходного задания: NaN не отвергается. Фиксируем, не скрываем.
    assert math.isnan(cost(10, float("nan"), False))
