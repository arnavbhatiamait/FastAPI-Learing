from .utils import *
from routers.auth import get_db, get_current_user,authenticate_user
from routers.auth import *
from fastapi import status
import pytest

app.dependency_overrides[get_db] = override_get_db



def test_authenticate_user(test_user):
    db = TestingSessionLocal()
    user = authenticate_user("codingwithrobytest", "testpassword", db)
    assert user is not None
    assert user.username == test_user.username

    non_existent_user = authenticate_user("wronguser", "testpassword", db)
    assert non_existent_user is False
    

def test_create_access_token(test_user):
    from datetime import timedelta
    from routers.auth import create_access_token

    token = create_access_token(
        username=test_user.username, user_id=test_user.id, role=test_user.role,
        expires_delta=timedelta(minutes=15)
    )
    assert token is not None

    decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM],options={"verify_signature": False})
    assert decoded_token.get("sub") == test_user.username
    assert decoded_token.get("user_id") == test_user.id
    assert decoded_token.get("role") == test_user.role

@pytest.mark.asyncio
async def test_get_current_user_valid_token(test_user):
    token = create_access_token(
        username=test_user.username, user_id=test_user.id, role=test_user.role,
        expires_delta=timedelta(minutes=15)
    )
    app.dependency_overrides[get_current_user] = lambda: {"username": test_user.username, "user_id": test_user.id, "role": test_user.role}
    response = client.get("/user/user", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["username"] == test_user.username
    assert response.json()["id"] == test_user.id
    assert response.json()["role"] == test_user.role

@pytest.mark.asyncio
async def test_get_current_user_missing_payload():
    encode={'role':'user'}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    with pytest.raises(HTTPException) as excinfo:
        await get_current_user(token, TestingSessionLocal())
    
    assert excinfo.value.status_code == status.HTTP_401_UNAUTHORIZED
    assert excinfo.value.detail == "Invalid token"