from fastapi import APIRouter, Path, Query, HTTPException, Body,Depends
import models
from pydantic import BaseModel, Field
from database import SessionLocal, engine, base
from typing import Annotated
from sqlalchemy.orm import Session
from starlette import status
from .auth import get_current_user
from routers import auth

# ! This will create the tables in the database if they don't exist already
models.base.metadata.create_all(bind=engine)

app = APIRouter(prefix='/todos', tags=['todos'])

app.include_router(auth.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
    
class TodoRequest(BaseModel):
    title: str = Field(min_length=3)
    description: str = Field(min_length=3, max_length=100)
    priority: int = Field(gt=0, lt=6)
    complete: bool=False


db_dependency=Annotated[Session,Depends(get_db)]
# ! for validation of the user
user_dependency=Annotated[dict,Depends(get_current_user)]
@app.get("/",status_code=status.HTTP_200_OK)
async def read_all(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    return db.query(models.Todo).filter(models.Todo.owner_id==user['user_id']).all()


@app.get("/todo/{todo_id}",status_code=status.HTTP_200_OK)
async def read_todo( user: user_dependency, db: db_dependency,todo_id:int=Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    

    todo=db.query(models.Todo).filter(models.Todo.id==todo_id).filter(models.Todo.owner_id==user['user_id']).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo

@app.post("/create-todo",status_code=status.HTTP_201_CREATED)
async def create_todo(user: user_dependency, db: db_dependency, todo_request: TodoRequest):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    new_todo = models.Todo(**todo_request.model_dump(), owner_id=user['user_id'])
    db.add(new_todo)
    db.commit()
    # db.refresh(new_todo)
    return {"message": "Todo created successfully", "todo": new_todo}


@app.put("/update-todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(gt=0), todo_request: TodoRequest = Body()):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    todo_model = db.query(models.Todo).filter(models.Todo.id == todo_id).filter(models.Todo.owner_id == user['user_id']).first()
    if not todo_model:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete
    db.commit()

@app.delete('/delete-todo/{todo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(user: user_dependency, db:db_dependency, todo_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    todo_model = db.query(models.Todo).filter(models.Todo.id == todo_id).filter(models.Todo.owner_id == user['user_id']).first()
    if not todo_model:
        raise HTTPException(status_code=404, detail="Todo not found")
    if todo_model.owner_id != user['user_id']:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    db.delete(todo_model)
    db.commit()

@app.patch("/update-todo-partially/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def update_todo_patch(user: user_dependency, db:db_dependency, todo_id: int = Path(gt=0), title: str = None, description: str = None, priority: int = Query(None, gt=0, lt=6), complete: bool = None):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")    
    todo_model = db.query(models.Todo).filter(models.Todo.id == todo_id).first()
    if not todo_model:
        raise HTTPException(status_code=404, detail="Todo not found")
    if todo_model.owner_id != user['user_id']:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
    if title is not None:
        todo_model.title = title
    if description is not None:
        todo_model.description = description
    if priority is not None:
        todo_model.priority = priority
    if complete is not None:
        todo_model.complete = complete
    db.commit()
    