from fastapi.security import OAuth2PasswordBearer
from typing import Optional
from datetime import datetime, timedelta, timezone 
from fastapi import HTTPException, Depends, status
from sqlalchemy.orm import Session
from db.database import get_db
from models import User 
from jose import jwt, JWTError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

SECRET_KEY = '7d0d043d42152811dcf6315c406ff99e4f4578a81085db19cf317b0c0d4da84a'
ALGORITHM = 'HS256'

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
  
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        username: str = payload.get("username") 
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
   
    user = db.query(User).filter(User.username == username).first()
    if user is None:
        raise credentials_exception
    return user
