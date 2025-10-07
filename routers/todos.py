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
    prefix="/todos",
    tags=['todos']
)







def  get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session , Depends(get_db)]
user_dependency = Annotated[dict , Depends(get_current_user)]

class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: int
    complete: bool = False
# If you already renamed the DB c

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[int] = None
    complete: Optional[bool] = None

@router.get('/')
def read_all(db: db_dependency):
    return db.query(Todos).all()

@router.get('/userTodos')
def read_user_todo(user: user_dependency , db :db_dependency):
    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()

@router.get("/welcome")
async def created_routes():
    return {"message" :"routing auth todos to main "}



@router.get("/{todo_id}")
def read_todo(
    user: user_dependency,
    db: db_dependency = None,
    todo_id: int = Path(..., ge=0),
):
    if not user:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo_model = (
        db.query(Todos)
        .filter(Todos.id == todo_id)
        .filter(Todos.owner_id == user["id"])
        .first()
    )
    if todo_model is not None:
        return todo_model

    raise HTTPException(status_code=404, detail="Todo not found")



@router.post("/create")
async def create_todos(
    user : user_dependency ,
    new_todo: TodoCreate,                             # <- request body as Pydantic model
    db: db_dependency
):

    if user is None :
        raise  HTTPException(status_code=401, detail="User not found")
    todo = Todos (
        title=new_todo.title,
        description=new_todo.description,
        priority=new_todo.priority,
        complete=new_todo.complete,
        owner_id = user.get("id")
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)   # refresh to get the auto-generated ID
    return todo        # FastAPI will serialize it to JSON


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    user : user_dependency ,
    todo_id: int = Path(..., gt=0), # required path param
    db: db_dependency = None  , # DB session
):
    if user is None :
        raise HTTPException(status_code= 401 , detail="not authorized")

    todo = db.query(Todos).filter(Todos.id == todo_id)\
        .filter(Todos.owner_id == user.get("id")).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.query(Todos).filter(Todos.id == todo_id).filter(Todos.owner_id == user.get("id")).delete()
    db.commit()
    return  # 204 No Conten

@router.patch("/update_todo/{todo_id}" , status_code=status.HTTP_200_OK)
async  def update_todo(user: user_dependency , db :db_dependency ,
                       todo_id: int = Path(..., gt=0),
                       payload: TodoUpdate = None
                       ):
    if user is None:
        raise HTTPException(status_code=401, detail="not authorized")
    todo = (
        db.query(Todos)
        .filter(Todos.id == todo_id, Todos.owner_id == user.get("id"))
        .first()
    )
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
        # Apply only provided fields
    if payload.title is not None:
        todo.title = payload.title.strip()
    if payload.description is not None:
        todo.description = payload.description.strip()
    if payload.priority is not None:
        todo.priority = int(payload.priority)
    if payload.complete is not None:
        todo.complete = bool(payload.complete)

    db.commit()
    db.refresh(todo)
    return todo


