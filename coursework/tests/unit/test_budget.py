import pytest

from coursework.budget.ledger import Entry, summarize


@pytest.mark.parametrize(
    "entries,limit,spent,state",
    [
        ([], 0, 0, "exact"),
        ([], 1, 0, "within"),
        ([Entry("еда", 101)], 100, 101, "over"),
        ([Entry("еда", 100)], 100, 100, "exact"),
        ([Entry("еда", 99)], 100, 99, "within"),
    ],
)
def test_budget_states(entries, limit, spent, state):
    result = summarize(entries, limit)
    assert (result["spent"], result["remaining"], result["state"]) == (spent, limit - spent, state)


def test_category_normalization():
    assert summarize([Entry(" Еда ", 10), Entry("ЕДА", 20)], 100)["categories"] == {"еда": 30}


@pytest.mark.parametrize(
    "category,cents,error",
    [
        (" ", 1, ValueError),
        ("a", 0, ValueError),
        ("a", -1, ValueError),
        ("a", True, TypeError),
        ("a", 1.1, TypeError),
    ],
)
def test_entry_validation(category, cents, error):
    with pytest.raises(error):
        Entry(category, cents)


@pytest.mark.parametrize("limit", [-1, True, "100", 1.5])
def test_limit_validation(limit):
    with pytest.raises(ValueError):
        summarize([], limit)
