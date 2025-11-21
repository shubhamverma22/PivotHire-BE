# app/schemas/application_schemas.py
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

ApplicationStatus = Literal[
    "APPLIED",
    "VIEWED",
    "SHORTLISTED",
    "REJECTED",
    "HIRED",
]


class ApplicationCreate(BaseModel):
    job_id: str = Field(..., example="675f5b9e9f0e4a1c12345678")
    cover_letter: Optional[str] = Field(
        None,
        example="I'm an ex-founder with 5+ years in SaaS, here's why I'm a good fit..."
    )


class ApplicationResponse(BaseModel):
    id: str
    user_id: str
    job_id: str
    company_id: str
    status: ApplicationStatus
    cover_letter: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
