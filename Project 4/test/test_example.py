import pytest
def test_equal():
    assert 1 == 6
    assert "hello" == "hello1234567"

def test_instance():
    assert isinstance(1, int)
    assert isinstance("hello", str)
    assert isinstance(1.5, float)

def test_boolean():
    assert type("hello") == str
    assert type("World") == str

def test_grater_than():
    assert 5 > 3
    assert 10 < 2

def test_list():
    my_list = [1, 2, 3, 4, 5]
    assert len(my_list) == 5
    assert my_list[0] == 1
    assert my_list[-1] == 5
    assert 3 in my_list
    assert 6 not in my_list