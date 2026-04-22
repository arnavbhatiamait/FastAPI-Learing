from fastapi import FastAPI, Path, Query, HTTPException, Body,Depends
import models
from pydantic import BaseModel, Field
from database import SessionLocal, engine, base
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status

from routers import auth
from routers import todos
from routers import admin
from routers import users

# ! This will create the tables in the database if they don't exist already
models.base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/healthy")
async def healthy():
    return {"message": "Healthy"}

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(todos.app)
# app
