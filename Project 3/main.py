from fastapi import FastAPI, Path, Query, HTTPException, Body,Depends
import models
from database import SessionLocal, engine, base
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
# ! This will create the tables in the database if they don't exist already
models.base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
db_dependency=Annotated[Session,Depends(get_db)]

@app.get("/",status_code=status.HTTP_200_OK)
async def read_all(db: db_dependency):
    return db.query(models.Todo).all()


@app.get("/todo/{todo_id}",status_code=status.HTTP_200_OK)
async def read_todo( db: db_dependency,todo_id:int=Path(gt=0)):
    todo=db.query(models.Todo).filter(models.Todo.id==todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

