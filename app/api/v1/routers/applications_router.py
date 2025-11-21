# app/api/v1/routers/applications_router.py
import logging
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId

from app.db.mongo import get_database
from app.api.v1.routers.auth_router import get_current_user
from app.schemas.auth_schemas import UserPublic
from app.schemas.application_schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatus,
)
from app.services.subscription_service import enforce_application_limit

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/applications",
    tags=["applications"],
)

APPLICATIONS_COLLECTION = "applications"
JOBS_COLLECTION = "jobs"
COMPANIES_COLLECTION = "companies"


def serialize_application(doc) -> ApplicationResponse:
    return ApplicationResponse(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        job_id=str(doc["job_id"]),
        company_id=str(doc["company_id"]),
        status=doc.get("status", "APPLIED"),
        cover_letter=doc.get("cover_letter"),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
async def create_application(
    payload: ApplicationCreate,
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    if current_user.role != "EX_FOUNDER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ex-founders can apply to jobs",
        )

    jobs_col = db[JOBS_COLLECTION]
    companies_col = db[COMPANIES_COLLECTION]
    applications_col = db[APPLICATIONS_COLLECTION]

    # Validate job_id
    try:
        job_oid = ObjectId(payload.job_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job_id",
        )

    job = await jobs_col.find_one({"_id": job_oid, "is_active": True})
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found or inactive",
        )

    company_id = job.get("company_id")
    company = await companies_col.find_one({"_id": company_id})
    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid company for this job",
        )

    # Prevent duplicate application first
    existing = await applications_col.find_one({
        "user_id": current_user.id,
        "job_id": job_oid,
    })
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already applied to this job",
        )

    # 🔴 Enforce FREE plan limit (5 apps/month by default)
    await enforce_application_limit(db, current_user.id)

    now = datetime.utcnow()

    app_doc = {
        "user_id": current_user.id,
        "job_id": job_oid,
        "company_id": company_id,
        "status": "APPLIED",
        "cover_letter": payload.cover_letter,
        "created_at": now,
        "updated_at": now,
    }

    result = await applications_col.insert_one(app_doc)
    app_doc["_id"] = result.inserted_id

    logger.info(
        f"Application created id={result.inserted_id} user_id={current_user.id} job_id={job_oid}"
    )
    return serialize_application(app_doc)


@router.get("/my", response_model=List[ApplicationResponse])
async def list_my_applications(
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    List all applications created by the logged-in EX_FOUNDER.
    """
    if current_user.role != "EX_FOUNDER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ex-founders can view their applications",
        )

    applications_col = db[APPLICATIONS_COLLECTION]

    cursor = applications_col.find({"user_id": current_user.id}).sort("created_at", -1)
    applications = [serialize_application(doc) async for doc in cursor]
    return applications


@router.get("/job/{job_id}", response_model=List[ApplicationResponse])
async def list_applications_for_job(
    job_id: str,
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    List applications for a given job.
    Only COMPANY_ADMIN of that company can see this.
    """
    if current_user.role != "COMPANY_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only company admins can view applicants",
        )

    jobs_col = db[JOBS_COLLECTION]
    companies_col = db[COMPANIES_COLLECTION]
    applications_col = db[APPLICATIONS_COLLECTION]

    try:
        job_oid = ObjectId(job_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid job_id",
        )

    # Ensure job belongs to this company admin
    company = await companies_col.find_one({"user_id": current_user.id})
    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Create your company profile before viewing applicants",
        )

    job = await jobs_col.find_one({"_id": job_oid})
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found",
        )

    if job.get("company_id") != company["_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not allowed to view applicants for this job",
        )

    cursor = applications_col.find({"job_id": job_oid}).sort("created_at", -1)
    applications = [serialize_application(doc) async for doc in cursor]
    return applications
