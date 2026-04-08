import pytest
from simple_library_01.functions import get_month_days

@pytest.mark.parametrize("year, month, expected", [
    (1930, 2, 30),
    (1930, 20, 30),
    (2024, 2, 29),
    (2023, 2, 28),
    (2021, 4, 30),
    (2019, 6, 30),
    (2017, 9, 30),
    (2013, 11, 30),
    (2023, 1, 31),
    (2023, 3, 31)
])
def test_get_month_days(year, month, expected):
    assert get_month_days(year, month) == expected

@pytest.mark.parametrize("month", [0, 100, -1])
def test_get_month_days_is_invalid_month(month):
    with pytest.raises(AttributeError):
        get_month_days(2023, month)
