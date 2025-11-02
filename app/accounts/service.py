# app/accounts/service.py

from fastapi import HTTPException, status
from app.common.security import hash_password, verify_password, create_access_token
from .repo import create_user, get_user_by_email, get_user_by_id

async def signup(db, email: str, password: str):
    existing = await get_user_by_email(db, email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    u = await create_user(db, email, hash_password(password), roles=["founder"])
    token = create_access_token(str(u["id"]))
    return {"token": token}

# Login: check user exists, verify password, return token
async def login(db, email: str, password: str):
    u = await get_user_by_email(db, email)
    if not u or not verify_password(password, u["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(str(u["id"]))
    return {"token": token}

# Get the current authenticated user's info (used for "me")
async def get_me(db, user_id: str):
    u = await get_user_by_id(db, user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": u["id"], "email": u["email"], "roles": u.get("roles", [])}
