# app/schemas/auth_schemas.py
from pydantic import BaseModel, EmailStr
from typing import Optional, Literal

# request body for registration
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: Literal["EX_FOUNDER", "COMPANY_ADMIN"]  # admin we'll create manually

# request body for login
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# what we return to frontend for user info
class UserPublic(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    is_active: bool

# token response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
