from typing import Optional
from pydantic import BaseModel

class ProductCreate(BaseModel):
    id: int
    name: str
    price: int
    description: Optional[str] = None  

class ProductResponse(BaseModel):
    id: int
    name: str
    price: int
    description: Optional[str] = None 
    class Config:   
        from_attributes = True
class UserBase(BaseModel):
    username: str
    email: str
    password: str  
    
class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    password: str

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str