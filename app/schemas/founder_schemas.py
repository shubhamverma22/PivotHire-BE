# app/schemas/founder_schemas.py
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional


class StartupExperience(BaseModel):
    startup_name: str = Field(..., example="Acme SaaS")
    role: str = Field(..., example="Co-founder & CTO")
    duration_months: int = Field(..., ge=0, example=36)
    description: Optional[str] = Field(
        None, example="Built v1 and scaled to 500+ customers")


class FounderProfileBase(BaseModel):
    headline: Optional[str] = Field(None, example="Ex-founder of SaaS startup")
    location: Optional[str] = Field(None, example="Mumbai, India")
    years_of_experience: Optional[int] = Field(None, ge=0, example=6)
    startup_experience: List[StartupExperience] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list, example=[
                              "Node.js", "FastAPI", "Product"])
    bio: Optional[str] = Field(None, example="Tell us about yourself...")
    linkedin_url: Optional[HttpUrl] = None
    website_url: Optional[HttpUrl] = None


class FounderProfileCreateUpdate(FounderProfileBase):
    """Used for create or update. All fields optional -> partial update allowed."""
    pass


class FounderProfileResponse(FounderProfileBase):
    id: str
    user_id: str

    class Config:
        orm_mode = True
