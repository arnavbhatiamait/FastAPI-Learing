from fastapi import FastAPI, Path, Query, HTTPException, Body
from fastapi import APIRouter


router=APIRouter()

@router.post("/login")
async def login(username:str=Body(), password:str=Body()):
    if username=='admin' and password=='admin':
        return {"message": "Login successful"}
    raise HTTPException(status_code=401, detail='Invalid username or password')
