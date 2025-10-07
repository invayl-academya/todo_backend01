from typing import Annotated, Optional

from pydantic import BaseModel
from sqlalchemy.orm import  Session
from fastapi import APIRouter , Depends, HTTPException, Path
from starlette import status

from   ..models import   Todos
from ..database import  SessionLocal
from .auth import get_current_user
# from routers import  auth

router = APIRouter(
    prefix="/admin",
    tags=['admin']
)







def  get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session , Depends(get_db)]
user_dependency = Annotated[dict , Depends(get_current_user)]


@router.get("/todos" , status_code=status.HTTP_200_OK)
async  def get_list_todos (user :user_dependency , db :db_dependency) :
    if user is None or user.get('user_role') != "admin" :
        raise  HTTPException(status_code = 404 , detail="Authentication Failed")
    return  db.query(Todos).all()


@router.delete("/todos/{todo_id}" , status_code=status.HTTP_200_OK)
async  def delete_todo_admin(user :user_dependency , db :db_dependency , todo_id : int = Path(gt=0)):
    if user is None or user.get("user_role") != "admin" :
        raise  HTTPException(status_code=404 , detail= "Only admin can delete")
    todo_model = db.query(Todos).filter(Todos.id == todo_id).first()
    if todo_model is None :
        raise  HTTPException(404 , detail="not Fuond todo")
    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()
