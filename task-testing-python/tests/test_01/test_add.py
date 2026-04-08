import pytest
from simple_library_01.functions import add

@pytest.mark.parametrize("first, second, third", [
    (1, 2, 3),
    (-2, -3, -5),
    (0, 0 , 0)
])
def test_add(first, second, third):
    assert add(first, second) == third


