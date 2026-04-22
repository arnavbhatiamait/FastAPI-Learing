import os
from dotenv import load_dotenv
import pytest

load_dotenv()
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from database import base
from main import app
from routers.todos import get_db, get_current_user
from fastapi.testclient import TestClient
from fastapi import status
from models import Users, Todo

client = TestClient(app)

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    poolclass=StaticPool,
    # connect_args
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def ovveride_get_current_user():
    return {"user_id": 1, "username": "testuser", "role": "admin"}


app.dependency_overrides[get_current_user] = ovveride_get_current_user
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def test_user():
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos"))
        connection.execute(text("DELETE FROM users"))
        connection.commit()

    user = Users(
        id=1,
        username="testuser",
        email="testuser@email.com",
        first_name="Test",
        last_name="User",
        hashed_password="not_used_in_todo_tests",
        role="admin",
        is_active=True,
    )
    db = TestingSessionLocal()
    db.add(user)
    db.commit()

    yield user
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM users"))
        connection.commit()


@pytest.fixture()
def test_todo(test_user):
    todo = Todo(
        title="Test Todo",
        description="This is a test todo",
        priority=1,
        complete=False,
        owner_id=test_user.id,
    )
    db = TestingSessionLocal()
    db.add(todo)
    db.commit()

    yield todo
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos"))
        # connection.execute("DELETE FROM users")
        connection.commit()


def test_read_all_authenticated(test_todo):
    response = client.get(f"/todos/todo/{test_todo.id}")
    # assert isinstance(response.json(), list)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "complete": False,
        "description": "This is a test todo",
        "id": test_todo.id,
        "owner_id": 1,
        "priority": 1,
        "title": "Test Todo",
    }


def test_read_one_authenticated_not_found():
    response = client.get("/todos/todo/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Todo not found"}


def test_create_todo(test_todo):
    request_data = {
        "title": "New Todo",
        "description": "This is a new todo",
        "priority": 2,
        "complete": False,
    }
    response = client.post("/todos/create-todo", json=request_data)
    assert response.status_code == status.HTTP_201_CREATED

    db = TestingSessionLocal()
    todo = db.query(Todo).filter(Todo.title == request_data["title"]).first()
    assert todo is not None
    assert todo.title == request_data["title"]
    assert todo.description == request_data["description"]


def test_update_todo(test_todo):
    request_data = {
        "title": "Updated Todo",
        "description": "This is an updated todo",
        "priority": 3,
        "complete": True,
    }
    response = client.put(f"/todos/update-todo/{test_todo.id}", json=request_data)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    db = TestingSessionLocal()
    todo = db.query(Todo).filter(Todo.id == test_todo.id).first()
    assert todo is not None
    assert todo.title == request_data["title"]
    assert todo.description == request_data["description"]
    assert todo.priority == request_data["priority"]
    assert todo.complete == request_data["complete"]


def test_update_todo_not_found():
    request_data = {
        "title": "Updated Todo",
        "description": "This is an updated todo",
        "priority": 3,
        "complete": True,
    }
    response = client.put("/todo/update-todo/999", json=request_data)
    assert response.status_code == 404
    assert response.json() == {"detail": "Not Found"}
