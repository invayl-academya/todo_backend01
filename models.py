from sqlalchemy.dialects.oracle import NUMBER

from .database import  Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime


class Users(Base) :
    __tablename__ = "users"

    id = Column(Integer , primary_key=True , index=True)
    email = Column(String , unique=True)
    username = Column(String , unique=True)
    first_name = Column(String)
    last_name = Column(String)
    hashed_password = Column(String)
    is_active =Column(Boolean , default=True)
    role = Column(String)
    # phone_number = Column(String) to add new data u need Alembic in your app
    #after miggration alembic upgrade add phone_number
    phone_number = Column(String)


class Todos(Base):
    __tablename__ =  "todos"

    id = Column(Integer , primary_key=True , index=True)
    title = Column(String)
    description = Column("descrption", String)  # map to existing DB column  # ← map to existing column name
    priority = Column(Integer)
    complete = Column(Boolean , default=False)
    owner_id = Column(Integer , ForeignKey("users.id"))
    due_date = Column(DateTime, nullable=True)  # 🆕 new column
