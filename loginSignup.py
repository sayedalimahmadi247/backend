from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from db import db_user
from db.hashing import Hash
from auth.authentication import create_access_token
from schemas import UserResponse,  UserUpdate, UserBase, UserLogin
from models import User

router = APIRouter()





@router.post("/signup", response_model=UserResponse)
def signup(request: UserBase, db: Session = Depends(get_db)):
    return db_user.create_user(db, request)

@router.post("/login-api")
def login(request: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == request.username).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="user not found")

    if not Hash.verify(user.password, request.password):
        raise HTTPException(status_code=401, detail="password is wrong")

    access_token = create_access_token(data={'username': user.username})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email
        }
    }

# updateUser
@router.patch("/users/{username}", response_model=UserResponse)
def update_user(
    username: str,
    request: UserUpdate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found"
        )
    if request.username is not None:
        user.username = request.username
    if request.email is not None:
        user.email = request.email
    db.commit()
    db.refresh(user)

    return user