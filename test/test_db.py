# todoApp/test/test_db.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.pool import StaticPool
from ..database import Base
from ..main import  app
from ..routers.todos import get_db , get_current_user
from fastapi.testclient import TestClient
from fastapi import status
# from urllib3.poolmanager import pool_classes_by_scheme


# Use SQLite for testing — it creates a lightweight local file (testdb.db)
SQLALCHEMY_DATABASE_URL = "sqlite:///./testdb.db"

# The `check_same_thread=False` flag allows using the same connection in multiple threads
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False},
    poolclass = StaticPool,
)

# Create a session factory (similar to your main DB setup)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a fresh base for models (not shared with production)
Base.metadata.create_all(bind=engine)




# Dependency override for FastAPI tests
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


def override_current_user () :
    return  {"username" :"yusuftest" ,  "id" :1 , "user_role" :"admin"}




app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_current_user] = override_current_user


client = TestClient(app)

def test_read_auth():
    response = client.get("/todos")
    assert response.status_code == status.HTTP_200_OK
    # assert response.json() == {"status": "healthy"}


# def test_create_todo_and_list_for_user():
#     # create
#     payload = {
#         "title": "Write pytest",
#         "description": "Add tests for todos",
#         "priority": 2,
#         "complete": False
#     }
#     r = client.post("/todos/create", json=payload)
#     assert r.status_code == status.HTTP_200_OK
#
#     todo = r.json()
#     assert "id" in todo and isinstance(todo["id"], int)
#     assert todo["title"] == payload["title"]
#     assert todo["description"] == payload["description"]
#     assert todo["priority"] == payload["priority"]
#     assert todo["complete"] == payload["complete"]
#     # created under the overridden user (id=1)
#     assert todo["owner_id"] == 1
#
#     # list user todos and confirm it exists
#     r = client.get("/todos/userTodos")
#     assert r.status_code == status.HTTP_200_OK
#     items = r.json()
#     assert any(t["id"] == todo["id"] for t in items)