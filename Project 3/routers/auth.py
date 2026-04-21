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
from jose import JWTError, jwt
from datetime import datetime, timedelta

SECRET_KEY='123456789x,rtfghhchrhfiuvhiluvfhniljniuuiyh723873`'
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

router=APIRouter(
    prefix="/auth",
    tags=["auth"]
)

bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")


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


class Token(BaseModel):
    access_token: str
    token_type: str

db_dependency = Annotated[Session, Depends(get_db)]


async def get_current_user(token:Annotated[str, Depends(oauth2_bearer)], db: db_dependency):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        user_role: str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
        return {"username": username, "user_id": user_id, "role": user_role}
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    

@router.post("/", status_code=status.HTTP_201_CREATED)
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

def create_access_token(username: str,user_id: int,role: str,expires_delta: timedelta):
    encode={
        "sub": username,
        "user_id": user_id,
        "role": role
    }
    expire = datetime.now() + expires_delta
    encode.update({"exp": expire})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


@router.post("/token", status_code=status.HTTP_200_OK,response_model=Token)
async def login_for_access_token(db:db_dependency ,form_data: OAuth2PasswordRequestForm = Depends(), ):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
    token=create_access_token(user.username,user.id, user.role, timedelta(minutes=20))
    
    return Token(access_token=token, token_type="bearer")