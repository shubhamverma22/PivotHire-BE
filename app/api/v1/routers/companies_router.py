# app/api/v1/routers/companies_router.py
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongo import get_database
from app.api.v1.routers.auth_router import get_current_user
from app.schemas.auth_schemas import UserPublic
from app.schemas.company_schemas import (
    CompanyCreateUpdate,
    CompanyResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/companies",
    tags=["companies"],
)

COLLECTION_NAME = "companies"

def serialize_company(doc) -> CompanyResponse:
    return CompanyResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        name=doc["name"],
        website_url=doc.get("website_url"),
        logo_url=doc.get("logo_url"),
        location=doc.get("location"),
        size_range=doc.get("size_range"),
        description=doc.get("description"),
        industries=doc.get("industries", []),
    )

@router.get("/me", response_model=CompanyResponse)
async def get_my_company(
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    Get the company profile for logged-in COMPANY_ADMIN user.
    """
    if current_user.role != "COMPANY_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only company admins can access company profile",
        )

    col = db[COLLECTION_NAME]
    company = await col.find_one({"user_id": current_user.id})

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found. Please create one.",
        )

    return serialize_company(company)


@router.put("/me", response_model=CompanyResponse)
async def upsert_my_company(
    payload: CompanyCreateUpdate,
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    Create or update the company profile for logged-in COMPANY_ADMIN.
    """
    if current_user.role != "COMPANY_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only company admins can update company profile",
        )

    col = db[COLLECTION_NAME]
    now = datetime.utcnow()

    # Convert Pydantic -> plain dict
    try:
        data = payload.model_dump()
    except AttributeError:
        data = payload.dict()

    # Convert URLs to strings
    if "website_url" in data and data["website_url"] is not None:
        data["website_url"] = str(data["website_url"])
    if "logo_url" in data and data["logo_url"] is not None:
        data["logo_url"] = str(data["logo_url"])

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

    company = await col.find_one({"user_id": current_user.id})
    logger.info(f"Company profile upserted for user_id={current_user.id}")
    return serialize_company(company)
