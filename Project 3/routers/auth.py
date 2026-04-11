from fastapi import FastAPI, Path, Query, HTTPException, Body,Depends
from typing import Annotated
from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette import status
from models import Users
from database import SessionLocal, engine, base
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import bcrypt 
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
router=APIRouter()

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')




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
        hashed_password=bcrypt_context.hash(create_user_request.password),
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        is_active=True

    )
    db.add(new_user)
    db.commit()
    return {"message": "User created successfully", "user": new_user}

def authenticate_user( username: str, password: str, db= db_dependency()):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user



@router.post("/token", status_code=status.HTTP_200_OK)
async def login_for_access_token(db:db_dependency ,form_data: OAuth2PasswordRequestForm = Depends(), ):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    
    return {"authentication": "successful", "user": user.username}