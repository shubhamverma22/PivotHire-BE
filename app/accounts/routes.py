# app/accounts/routes.py

from fastapi import APIRouter, Depends
from app.db.mongo import get_db
from .schemas import SignupIn, LoginIn, UserOut
from .service import signup, login, get_me
from app.common.security import get_current_user_id

router = APIRouter(prefix="/auth", tags=["Accounts"])

# Signup endpoint (POST /api/auth/signup)
@router.post("/signup")
async def signup_route(payload: SignupIn, db=Depends(get_db)):
    # Accepts signup data, creates user, returns JWT token
    return await signup(db, payload.email, payload.password)

# Login endpoint (POST /api/auth/login)
@router.post("/login")
async def login_route(payload: LoginIn, db=Depends(get_db)):
    # Accepts credentials, checks them, returns JWT token
    return await login(db, payload.email, payload.password)

# Me endpoint (GET /api/auth/me)
@router.get("/me", response_model=UserOut)
async def me_route(db=Depends(get_db), user_id=Depends(get_current_user_id)):
    # Returns info about the current user, using JWT for auth
    return await get_me(db, user_id)
