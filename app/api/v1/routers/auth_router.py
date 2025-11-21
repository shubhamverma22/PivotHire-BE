# app/api/v1/routers/auth_router.py
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from typing import Optional
from bson import ObjectId
from datetime import datetime

from app.schemas.auth_schemas import (
    RegisterRequest,
    LoginRequest,
    UserPublic,
    TokenResponse,
)
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from app.db.mongo import get_database

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def serialize_user(doc) -> UserPublic:
    return UserPublic(
        id=str(doc["_id"]),
        email=doc["email"],
        full_name=doc.get("full_name", ""),
        role=doc.get("role", "EX_FOUNDER"),
        is_active=doc.get("is_active", True),
    )

@router.post("/register", response_model=UserPublic)
async def register_user(payload: RegisterRequest, db=Depends(get_database)):
    users_col = db["users"]

    existing = await users_col.find_one({"email": payload.email.lower()})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    user_doc = {
        "email": payload.email.lower(),
        "password_hash": hash_password(payload.password),
        "full_name": payload.full_name,
        "role": payload.role,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }

    result = await users_col.insert_one(user_doc)
    user_doc["_id"] = result.inserted_id
    return serialize_user(user_doc)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db=Depends(get_database)):
    users_col = db["users"]

    user = await users_col.find_one({"email": payload.email.lower()})
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    token = create_access_token(subject=str(user["_id"]))
    return TokenResponse(access_token=token)


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db=Depends(get_database),
) -> UserPublic:
    """
    Dependency that:
    1. reads Bearer token from Authorization header
    2. decodes it
    3. fetches user from DB
    4. returns UserPublic
    """
    subject = decode_access_token(token)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    users_col = db["users"]
    user = await users_col.find_one({"_id": ObjectId(subject)})
    if not user or not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return serialize_user(user)


@router.get("/me", response_model=UserPublic)
async def read_me(current_user: UserPublic = Depends(get_current_user)):
    """
    Simple test endpoint:
    - requires Authorization: Bearer <token>
    - returns current user
    """
    return current_user
