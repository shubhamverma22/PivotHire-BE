# app/schemas/company_schemas.py
from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional

class CompanyBase(BaseModel):
    name: str = Field(..., example="PivotHire Inc.")
    website_url: Optional[HttpUrl] = Field(None, example="https://pivothire.com")
    logo_url: Optional[HttpUrl] = Field(None, example="https://cdn.pivothire.com/logo.png")
    location: Optional[str] = Field(None, example="Bengaluru, India")
    size_range: Optional[str] = Field(None, example="11-50 employees")
    description: Optional[str] = Field(None, example="We help companies hire ex-founders.")
    industries: List[str] = Field(default_factory=list, example=["SaaS", "HRTech"])

class CompanyCreateUpdate(CompanyBase):
    """Used for create or update. All fields required as per MVP."""
    pass

class CompanyResponse(CompanyBase):
    id: str
    user_id: str

    class Config:
        orm_mode = True
