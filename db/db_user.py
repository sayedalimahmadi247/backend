from models import User
from schemas import UserBase
from db.hashing import Hash
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

def create_user(db: Session, request: UserBase):
    existing_user = db.query(User).filter((User.username == request.username) | (User.email == request.email)).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or Email already exists")

    new_user = User(
        username=request.username,
        email=request.email,
        password=Hash.bcrypt(request.password) 
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()