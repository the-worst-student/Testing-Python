import pytest
from simple_library_01.functions import is_leap


@pytest.mark.parametrize("year, expected", [
    (2023, False),
    (2024, True),
    (100, False),
    (400, True),
])
def test_is_leap(year, expected):
    assert is_leap(year) is expected


@pytest.mark.parametrize("year", [0, -1, -100])
def test_is_leap_invalid_year(year):
    with pytest.raises(AttributeError):
        is_leap(year)







