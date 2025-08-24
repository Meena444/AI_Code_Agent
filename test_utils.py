from ai_coding_agent import utils

def test_add():
    assert utils.add(2, 3) == 5

def test_subtract():
    assert utils.subtract(5, 3) == 2

def test_multiply():
    assert utils.multiply(4, 3) == 12

def test_divide():
    assert utils.divide(10, 2) == 5
