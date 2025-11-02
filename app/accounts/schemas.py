from pydantic import BaseModel, EmailStr, Field

# Request model for user signup
class SignupIn(BaseModel):
    email: EmailStr              # User's email, validated as proper email
    password: str = Field(min_length=8)  # Password, at least 8 characters

# Request model for login
class LoginIn(BaseModel):
    email: EmailStr
    password: str

# Response model for user info (sent to frontend)
class UserOut(BaseModel):
    id: str
    email: EmailStr
    roles: list[str]
