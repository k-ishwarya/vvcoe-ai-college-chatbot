from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, Literal
from datetime import datetime
import re


def _sanitize_text(v: str, max_len: int = 100) -> str:
    cleaned = re.sub(r"[\x00-\x1f\x7f<>]", "", v).strip()
    if not cleaned:
        raise ValueError("Value cannot be empty")
    if len(cleaned) > max_len:
        raise ValueError(f"Value cannot exceed {max_len} characters")
    return cleaned


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password cannot exceed 72 bytes")
        return v

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v):
        return _sanitize_text(v, max_len=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[Literal["user", "admin"]] = None
    is_active: Optional[bool] = None

    @field_validator("name")
    @classmethod
    def sanitize_name(cls, v):
        if v is None:
            return None
        return _sanitize_text(v, max_len=100)
