from typing import Optional
from pydantic import BaseModel, EmailStr

# ========================
# User Schemas
# ========================
class UserCreate(BaseModel):  
    username: str
    email: EmailStr
    password: str

class UserLogin(BaseModel): 
    email: EmailStr
    password: str

class UserActivate(BaseModel):  
    email: EmailStr
    code: str

class UserResponse(BaseModel):  
    id: int
    username: str
    email: EmailStr

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None

# ========================
# Product Schemas
# ========================
class ProductCreate(BaseModel):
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

# forgot and reset password
class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    code: str
    new_password: str