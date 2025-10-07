from datetime import timedelta, datetime, timezone
from typing import Annotated
from fastapi import APIRouter, Depends , HTTPException
from jose.constants import ALGORITHMS
from pydantic import BaseModel
from sqlalchemy.orm  import Session
from starlette import status
from fastapi.security import OAuth2PasswordRequestForm , OAuth2PasswordBearer
from jose import jwt, JWTError

from ..database import SessionLocal
from ..models import Users

from passlib.context import  CryptContext


userRoutes = APIRouter(
    prefix= "/auth",
    tags= ["auth"]
)

SECRET_KEY ="9e5f0e79e6f4459d9e0d3a8d40a4e9a274d6f5c2db4f07cfa0911c76db915a91"
ALGORITHMS = "HS256"

bcrypt_context = CryptContext(schemes=['bcrypt'] , deprecated='auto')
oauth2_bearer = OAuth2PasswordBearer(tokenUrl= "auth/login")

class CreateUserReqs(BaseModel) :
    username :str
    email :str
    first_name :str
    last_name :str
    password :str
    role :str
    phone_number :str

class Token(BaseModel):
    access_token :str
    token_type :str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session , Depends(get_db)]

@userRoutes.post('/register' , status_code=status.HTTP_201_CREATED)
async  def create_user(db:db_dependency ,
                       user_data : CreateUserReqs) :
    create_user_model = Users(
      username =  user_data.username ,
      email = user_data.email,
      first_name = user_data.first_name,
      last_name  = user_data.last_name ,
      role = user_data.role ,
      hashed_password = bcrypt_context.hash(user_data.password),
      is_active = True,
      phone_number = user_data.phone_number
    )

    db.add(create_user_model)
    db.commit()



def authenticate_user(username  :str , password :str , db):
     user = db.query(Users).filter(Users.username == username).first()
     if not user :
         return  False
         # raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="user not Found")
     if not bcrypt_context.verify(password , user.hashed_password):
         return  None
     return  user

def create_access_token   (username :str , user_id :int , role  :str , expires_delta : timedelta):
    encode = {
        "sub" : username ,
        "id" :user_id ,
        "role" :role
    }
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp" :expires})
    return  jwt.encode(encode , SECRET_KEY , algorithm=ALGORITHMS)


async  def get_current_user (token :Annotated[str , Depends(oauth2_bearer)]) :
    try:
        payload = jwt.decode(token , SECRET_KEY , algorithms=[ALGORITHMS])
        # extract claims safely
        username: str | None = payload.get("sub")
        user_id: int | None = payload.get("id")
        user_role  :str  = payload.get("role")
        if  username is None  or user_id is None:
            raise  HTTPException(status_code=status.HTTP_401_UNAUTHORIZED , detail="invalid credential ")
        return {
            "username" : username ,
            "id" :user_id ,
            "user_role" :user_role
        }
    except  JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token  ")



@userRoutes.post("/login" , response_model=Token)
async  def login_user( payload :Annotated[OAuth2PasswordRequestForm , Depends()],
                       db: db_dependency
                      ):
    user = authenticate_user(payload.username , payload.password , db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(user.username , user.id , user.role , timedelta(minutes=20))
    return {"access_token" : token , "token_type" : "bearer"}
