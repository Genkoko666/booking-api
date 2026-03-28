from datetime import datetime

from pydantic import BaseModel, EmailStr, ConfigDict


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserUpdate(UserCreate):
    pass

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class ResourcesCreate(BaseModel):
    name: str
    capacity: int

class ResourcesUpdate(ResourcesCreate):
    pass

class ResourcesResponse(BaseModel):
    id: int
    name: str
    capacity: int

    model_config = ConfigDict(from_attributes=True)

class ReservationsCreate(BaseModel):
    resource_id: int
    start_date: datetime
    end_date: datetime

class ReservationsUpdate(ReservationsCreate):
    pass

class ReservationsResponse(BaseModel):
    id: int
    user_id: int
    resource_id: int
    start_date: datetime
    end_date: datetime

    model_config = ConfigDict(from_attributes=True)