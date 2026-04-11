from fastapi import FastAPI, Path, Query, HTTPException, Body,Depends
from typing import Annotated
from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette import status
from models import Users
from database import SessionLocal, engine, base
from sqlalchemy.orm import Session
router=APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
class CreateUserRequest(BaseModel):
    username: str = Field(min_length=3)
    email: str = Field(min_length=3)
    first_name: str = Field(min_length=1)
    last_name: str = Field(min_length=1)
    password: str = Field(min_length=6)
    role: str = Field(min_length=1)

db_dependency = Annotated[Session, Depends(get_db)]

@router.post("/auth", status_code=status.HTTP_201_CREATED)
async def create_user(create_user_request: CreateUserRequest, db: db_dependency):
    new_user = Users(
        username=create_user_request.username,
        email=create_user_request.email,
        hashed_password=create_user_request.password,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        is_active=True

    )
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully", "user": new_user}