# app/api/v1/routers/founders_router.py
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongo import get_database
from app.api.v1.routers.auth_router import get_current_user
from app.schemas.auth_schemas import UserPublic
from app.schemas.founder_schemas import (
    FounderProfileCreateUpdate,
    FounderProfileResponse,
)

from bson import ObjectId

logger = logging.getLogger(__name__)

router = APIRouter()

COLLECTION_NAME = "founder_profiles"


def serialize_profile(doc) -> FounderProfileResponse:
    return FounderProfileResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        headline=doc.get("headline"),
        location=doc.get("location"),
        years_of_experience=doc.get("years_of_experience"),
        startup_experience=doc.get("startup_experience", []),
        skills=doc.get("skills", []),
        bio=doc.get("bio"),
        linkedin_url=doc.get("linkedin_url"),
        website_url=doc.get("website_url"),
    )


@router.get("/founders/me", response_model=FounderProfileResponse)
async def get_my_profile(
    db=Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    Get the logged-in ex-founder's profile.
    Only allowed for role=EX_FOUNDER.
    """
    if current_user.role != "EX_FOUNDER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ex-founders can have a founder profile",
        )

    col = db[COLLECTION_NAME]
    profile = await col.find_one({"user_id": current_user.id})

    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found. Please create one.",
        )

    return serialize_profile(profile)


@router.put("/founders/me", response_model=FounderProfileResponse)
async def upsert_my_profile(
    payload: FounderProfileCreateUpdate,
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    if current_user.role != "EX_FOUNDER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ex-founders can update a founder profile",
        )

    col = db[COLLECTION_NAME]
    now = datetime.utcnow()

    # 🔴 IMPORTANT PART: convert Pydantic model -> plain dict
    # Pydantic v2: model_dump; in v1: dict()
    try:
        data = payload.model_dump(exclude_unset=True)
    except AttributeError:
        # if you're on pydantic v1
        data = payload.dict(exclude_unset=True)

    # Convert HttpUrl objects to str (Mongo can't store HttpUrl directly)
    if "linkedin_url" in data and data["linkedin_url"] is not None:
        data["linkedin_url"] = str(data["linkedin_url"])

    if "website_url" in data and data["website_url"] is not None:
        data["website_url"] = str(data["website_url"])

    # Ensure startup_experience is list of dicts (usually already is after model_dump)
    if "startup_experience" in data and data["startup_experience"] is not None:
        data["startup_experience"] = [
            dict(exp) for exp in data["startup_experience"]
        ]

    data["updated_at"] = now

    await col.update_one(
        {"user_id": current_user.id},
        {
            "$set": data,
            "$setOnInsert": {
                "user_id": current_user.id,
                "created_at": now,
            },
        },
        upsert=True,
    )

    profile = await col.find_one({"user_id": current_user.id})
    logger.info(f"Founder profile upserted for user_id={current_user.id}")
    return serialize_profile(profile)

