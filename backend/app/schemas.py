from typing import Literal
from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=64)
    phone: str | None = Field(default=None, pattern=r"^\+?[0-9]{7,15}$")


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=64)


class ChangePasswordIn(BaseModel):
    old_password: str = Field(min_length=1, max_length=64)
    new_password: str = Field(min_length=8, max_length=64)

class ProfileIn(BaseModel):
    phone: str = Field(pattern=r"^\+?[0-9]{7,15}$")

class RecordIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: Literal["photo", "document", "screenshot", "other"] = "other"
    description: str = Field(min_length=1, max_length=5000)
    contact_phone: str | None = Field(default=None, pattern=r"^\+?[0-9]{7,15}$")
