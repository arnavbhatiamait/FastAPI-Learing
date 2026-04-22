from .utils import *
from routers.users import get_db
from routers.auth import get_current_user
from fastapi import status

app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_get_current_user


def test_return_user():
    response = client.get("/user/user")
    print(response.json())
    assert response.status_code == status.HTTP_200_OK
    assert response.json() is None


def test_change_password_success(test_user):
    response = client.put(
        "/user/password",
        json={"password": "testpassword", "new_password": "newtestpassword"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_change_password_wrong_password(test_user):
    response = client.put(
        "/user/password",
        json={"password": "wrongpassword", "new_password": "newtestpassword"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == {"detail": "Error on password change"}


def test_change_phone_number_success(test_user):
    response = client.put(
        "/user/phone-number/1234567890", json={"phone_number": "1234567890"}
    )
    assert response.status_code != status.HTTP_204_NO_CONTENT
