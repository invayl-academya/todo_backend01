
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from .models import Base
from .database import engine
from .routers import  auth , todos , admin , users


app = FastAPI()
Base.metadata.create_all(bind=engine)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get("/healthy")
def check_health() :
    return  { "status" : "healthy"}

# auth.routers.
app.include_router(auth.userRoutes)
app.include_router(todos.router)
app.include_router(admin.router)
app.include_router(users.router)



