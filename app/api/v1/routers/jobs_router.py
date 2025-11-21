# app/api/v1/routers/jobs_router.py
import logging
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db.mongo import get_database
from app.api.v1.routers.auth_router import get_current_user
from app.schemas.auth_schemas import UserPublic
from app.schemas.job_schemas import JobCreate, JobResponse

from bson import ObjectId

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/jobs",
    tags=["jobs"],
)

JOBS_COLLECTION = "jobs"
COMPANIES_COLLECTION = "companies"

def serialize_job(doc) -> JobResponse:
    return JobResponse(
        id=str(doc["_id"]),
        company_id=str(doc["company_id"]),
        title=doc["title"],
        location=doc["location"],
        employment_type=doc["employment_type"],
        work_mode=doc["work_mode"],
        min_salary=doc.get("min_salary"),
        max_salary=doc.get("max_salary"),
        currency=doc.get("currency"),
        experience_min=doc.get("experience_min"),
        experience_max=doc.get("experience_max"),
        required_skills=doc.get("required_skills", []),
        description=doc["description"],
        is_active=doc.get("is_active", True),
    )

@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    payload: JobCreate,
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    Create a job under the company of the logged-in COMPANY_ADMIN.
    """
    if current_user.role != "COMPANY_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only company admins can create jobs",
        )

    companies_col = db[COMPANIES_COLLECTION]
    jobs_col = db[JOBS_COLLECTION]

    # Ensure company profile exists
    company = await companies_col.find_one({"user_id": current_user.id})
    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Create your company profile before posting jobs",
        )

    try:
        data = payload.model_dump()
    except AttributeError:
        data = payload.dict()

    now = datetime.utcnow()
    job_doc = {
        **data,
        "company_id": company["_id"],
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }

    result = await jobs_col.insert_one(job_doc)
    job_doc["_id"] = result.inserted_id

    logger.info(f"Job created id={result.inserted_id} by company_id={company['_id']}")
    return serialize_job(job_doc)


@router.get("/my", response_model=List[JobResponse])
async def list_my_jobs(
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    List jobs posted by the logged-in COMPANY_ADMIN.
    """
    if current_user.role != "COMPANY_ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only company admins can list their jobs",
        )

    companies_col = db[COMPANIES_COLLECTION]
    jobs_col = db[JOBS_COLLECTION]

    company = await companies_col.find_one({"user_id": current_user.id})
    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Create your company profile before viewing jobs",
        )

    cursor = jobs_col.find({"company_id": company["_id"]}).sort("created_at", -1)
    jobs = [serialize_job(doc) async for doc in cursor]
    return jobs


@router.get("", response_model=List[JobResponse])
async def list_jobs(
    db = Depends(get_database),
    location: Optional[str] = Query(None, description="Filter by location (contains)"),
    employment_type: Optional[str] = Query(None, description="FULL_TIME/PART_TIME/etc."),
    work_mode: Optional[str] = Query(None, description="REMOTE/HYBRID/ONSITE"),
    skill: Optional[str] = Query(None, description="Filter by required skill (single)"),
):
    """
    Public job listing with basic filters.
    This will be used by ex-founders dashboard later.
    """
    jobs_col = db[JOBS_COLLECTION]

    query: dict = {"is_active": True}

    if location:
        # simple case-insensitive match
        query["location"] = {"$regex": location, "$options": "i"}

    if employment_type:
        query["employment_type"] = employment_type

    if work_mode:
        query["work_mode"] = work_mode

    if skill:
        query["required_skills"] = {"$in": [skill]}

    cursor = jobs_col.find(query).sort("created_at", -1).limit(50)
    jobs = [serialize_job(doc) async for doc in cursor]
    return jobs
