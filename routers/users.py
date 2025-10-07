from typing import Annotated, Optional

from passlib.context import CryptContext
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from ..models import Todos, Users
from ..database import SessionLocal
from .auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserVerification(BaseModel):
    password: str
    new_password: str = Field(min_length=8)


class UpdateUserInfo(BaseModel):
    username: Optional[str] = Field(default=None, min_length=3, max_length=50)
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    phone_number: Optional[str] = Field(default=None, max_length=25)


@router.get("/login_user", status_code=status.HTTP_200_OK)
async def get_login_user(user: user_dependency, db: db_dependency):
    if user is None or user.get("user_role") != "admin":
        raise HTTPException(status_code=404, detail="Authentication Failed")
    login_user = db.query(Users).filter(Users.id == user.get("id")).first()
    return login_user


@router.get("/list", status_code=status.HTTP_200_OK)
async def get_users(user: user_dependency, db: db_dependency):
    if user is None or user.get("user_role") != "admin":
        raise HTTPException(status_code=404, detail="Authentication Failed")
    list_users = db.query(Users).all()
    return list_users


@router.put("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
        user: user_dependency,
        db: db_dependency,
        user_verification: UserVerification,
):
    if user is None:
        raise HTTPException(status_code=404, detail="Authentication Failed")

    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")

    if not bcrypt_context.verify(user_verification.password, user_model.hashed_password):
        raise HTTPException(status_code=403, detail="Failed / Try Login")

    user_model.hashed_password = bcrypt_context.hash(user_verification.new_password)
    db.add(user_model)
    db.commit()


@router.put("/update-user_info", status_code=status.HTTP_204_NO_CONTENT)
async def update_user_inf(
        user: user_dependency,
        db: db_dependency,
        payload: UpdateUserInfo,
):
    if user is None:
        raise HTTPException(status_code=404, detail="Authentication Failed")

    user_model = db.query(Users).filter(Users.id == user.get("id")).first()
    if not user_model:
        raise HTTPException(status_code=404, detail="User not found")

    # ensure at least one field provided
    if not any([
        payload.username is not None,
        payload.first_name is not None,
        payload.last_name is not None,
        payload.phone_number is not None,
    ]):
        raise HTTPException(status_code=400, detail="No fields provided to update")

    # apply updates only when provided
    if payload.username is not None:
        user_model.username = payload.username
    if payload.first_name is not None:
        user_model.first_name = payload.first_name
    if payload.last_name is not None:
        user_model.last_name = payload.last_name
    if payload.phone_number is not None:
        user_model.phone_number = payload.phone_number

    db.add(user_model)
    db.commit()

    # return safe fields only (exclude password, tokens, etc.)
    return {
        "id": user_model.id,
        "username": user_model.username,
        "first_name": user_model.first_name,
        "last_name": user_model.last_name,
        "phone_number": user_model.phone_number,
        "email": getattr(user_model, "email", None),
        "user_role": getattr(user_model, "user_role", None),
    }
