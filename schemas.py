from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    model_config = {"from_attributes": True}

class EventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    date: datetime
    location: Optional[str] = None
    capacity: int

class EventResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    date: datetime
    location: Optional[str]
    capacity: int
    created_by: Optional[int]
    model_config = {"from_attributes": True}

class RegistrationResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    registered_at: Optional[datetime] = None
    model_config = {"from_attributes": True}
