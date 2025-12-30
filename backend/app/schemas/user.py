from pydantic import BaseModel, EmailStr, UUID4, validator
from typing import Optional
from datetime import datetime

# Shared properties
class UserBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None

# Properties to receive via API on creation
class UserCreate(UserBase):
    password: str
    
    @validator("password")
    def password_min_length(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        return v

# Properties to receive via API on update
class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    avatar_url: Optional[str] = None

# Properties shared by models returned from API
class UserResponse(UserBase):
    id: str
    avatar_url: Optional[str] = None
    role: str
    created_at: datetime
    
    class Config:
        orm_mode = True 