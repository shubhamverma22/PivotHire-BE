# app/schemas/job_schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Literal

EmploymentType = Literal["FULL_TIME", "PART_TIME", "CONTRACT", "INTERNSHIP"]
WorkMode = Literal["REMOTE", "HYBRID", "ONSITE"]

class JobBase(BaseModel):
    title: str = Field(..., example="Senior Product Manager")
    location: str = Field(..., example="Remote (India)")
    employment_type: EmploymentType = Field(..., example="FULL_TIME")
    work_mode: WorkMode = Field(..., example="REMOTE")
    min_salary: Optional[int] = Field(None, example=3000000)   # yearly, in INR or USD
    max_salary: Optional[int] = Field(None, example=4500000)
    currency: Optional[str] = Field("INR", example="INR")
    experience_min: Optional[int] = Field(None, ge=0, example=4)
    experience_max: Optional[int] = Field(None, ge=0, example=8)
    required_skills: List[str] = Field(default_factory=list, example=["Product", "SaaS", "Ex-founder"])
    description: str = Field(..., example="We are looking for an ex-founder to lead product...")

class JobCreate(JobBase):
    """Used when company admin creates a job."""
    pass

class JobResponse(JobBase):
    id: str
    company_id: str
    is_active: bool

    class Config:
        orm_mode = True
