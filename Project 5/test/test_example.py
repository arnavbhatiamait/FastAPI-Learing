import pytest


def test_equal():
    assert 1 == 1
    assert "hello" == "hello"


def test_instance():
    assert isinstance(1, int)
    assert isinstance("hello", str)
    assert isinstance(1.5, float)


def test_boolean():
    assert type("hello") == str
    assert type("World") == str


def test_grater_than():
    assert 5 > 3
    assert 10 > 2


def test_list():
    my_list = [1, 2, 3, 4, 5]
    assert len(my_list) == 5
    assert my_list[0] == 1
    assert my_list[-1] == 5
    assert 3 in my_list
    assert 6 not in my_list


class Student:
    def __init__(self, name, age, major, yers):
        self.name = name
        self.age = age
        self.major = major
        self.years = yers


@pytest.fixture
def default_employee():
    return Student("Alice", 20, "Computer Science", 2)


def test_person():
    student1 = Student("Alice", 20, "Computer Science", 2)
    student2 = Student("Bob", 22, "Mathematics", 3)
    assert student1.name == "Alice"
    assert student1.age == 20
    assert student1.major == "Computer Science"
    assert student1.years == 2
    assert student2.name == "Bob"
    assert student2.age == 22
    assert student2.major == "Mathematics"
    assert student2.years == 3
