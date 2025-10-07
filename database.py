from sqlalchemy import create_engine
from sqlalchemy.orm import  sessionmaker
from sqlalchemy.ext.declarative import  declarative_base
#
# SQLALCHEMY_DATABASE_URL = "sqlite:///./todoapp.db" #create location on our DB

SQLALCHEMY_DATABASE_URL = "postgresql://postgres:invayl12345#@localhost:5432/todoDB"

engine = create_engine(SQLALCHEMY_DATABASE_URL )
SessionLocal = sessionmaker(autocommit= False , autoflush=False ,bind=engine)

Base = declarative_base()