# app/common/security.py

from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException, status, Request
from app.config import settings

# Set up password hashing context with bcrypt (industry standard)
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    # Hash a plain password for storage
    return pwd_ctx.hash(password)

def verify_password(password: str, password_hash: str) -> bool:
    # Check if a plain password matches stored hash
    return pwd_ctx.verify(password, password_hash)

def create_access_token(sub: str, minutes: int | None = None) -> str:
    # Generate JWT token for a user ID, with expiry
    exp = datetime.utcnow() + timedelta(minutes=minutes or settings.JWT_EXPIRE_MINUTES)
    return jwt.encode({"sub": sub, "exp": exp}, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str):
    # Decode JWT token and extract user ID ("sub")
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload["sub"]
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

# FastAPI dependency: extract current user's ID from Bearer token in header
async def get_current_user_id(request: Request):
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid auth header")
    token = auth.split(" ", 1)[1]
    return decode_access_token(token)
