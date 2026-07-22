from pydantic import BaseModel, EmailStr, Field
from datetime import date, datetime
from typing import Optional

class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class HabitEntryCreate(BaseModel):
    date: date
    study_hours: Optional[float] = Field(None, ge=0, le=24)
    sleep_hours: Optional[float] = Field(None, ge=0, le=24)
    screen_time_hours: Optional[float] = Field(None, ge=0, le=24)

class HabitEntryResponse(HabitEntryCreate):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True