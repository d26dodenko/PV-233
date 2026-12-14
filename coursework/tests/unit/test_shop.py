import pytest

from coursework.trailshop.domain import quote, search


@pytest.mark.parametrize("query,count", [("", 4), ("КОМПАС", 1), ("нет", 0), ("Термос", 1)])
def test_catalog_search(query, count):
    assert len(search(query)) == count


@pytest.mark.parametrize(
    "cart,total",
    [({}, 0), ({"compass": 1}, 1200), ({"flask": 20}, 48000), ({"compass": 2, "lamp": 3}, 7800)],
)
def test_server_totals(cart, total):
    rows, actual = quote(cart)
    assert actual == total
    assert len(rows) == len(cart)


@pytest.mark.parametrize(
    "cart", [{"unknown": 1}, {"lamp": 0}, {"lamp": 21}, {"lamp": True}, {"lamp": 1.5}, {"lamp": -1}]
)
def test_rejected_cart(cart):
    with pytest.raises(ValueError):
        quote(cart)
