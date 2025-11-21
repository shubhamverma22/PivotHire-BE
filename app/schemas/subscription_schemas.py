# app/schemas/subscription_schemas.py
from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

SubscriptionPlan = Literal["FREE", "PREMIUM"]

class SubscriptionInfoResponse(BaseModel):
    plan: SubscriptionPlan
    is_premium: bool

    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None

    applications_used_this_month: int
    applications_limit_per_month: Optional[int] = None
    remaining_applications_this_month: Optional[int] = None
