# app/services/subscription_service.py
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from fastapi import HTTPException, status

from app.core.config import settings

SUBSCRIPTIONS_COLLECTION = "subscriptions"
APPLICATIONS_COLLECTION = "applications"


def _get_month_range(now: datetime):
    """Return (start_of_month, start_of_next_month) in UTC."""
    month_start = datetime(now.year, now.month, 1)

    if now.month == 12:
        next_month = datetime(now.year + 1, 1, 1)
    else:
        next_month = datetime(now.year, now.month + 1, 1)

    return month_start, next_month


async def get_subscription_info_raw(db, user_id: str) -> Dict[str, Any]:
    """
    Core logic:
    - Determine effective plan for user (FREE or PREMIUM)
    - Count applications used this month
    - Compute remaining / limits
    """
    subs_col = db[SUBSCRIPTIONS_COLLECTION]
    applications_col = db[APPLICATIONS_COLLECTION]

    now = datetime.utcnow()

    # Find premium subscription (MVP: 1 doc per user)
    subs_doc = await subs_col.find_one({"user_id": user_id, "plan": "PREMIUM"})

    # For MVP, if doc exists -> treat as active premium
    # Later you can also check current_period_end > now for real expiry
    if subs_doc:
        plan = "PREMIUM"
        is_premium = True
        period_start = subs_doc.get("current_period_start")
        period_end = subs_doc.get("current_period_end")
    else:
        plan = "FREE"
        is_premium = False
        period_start = None
        period_end = None

    # Count applications this month
    month_start, next_month = _get_month_range(now)

    used = await applications_col.count_documents({
        "user_id": user_id,
        "created_at": {"$gte": month_start, "$lt": next_month},
    })

    if plan == "FREE":
        limit = settings.FREE_APPLY_LIMIT_PER_MONTH
        remaining = max(limit - used, 0)
    else:
        limit = None
        remaining = None

    return {
        "plan": plan,
        "is_premium": is_premium,
        "current_period_start": period_start,
        "current_period_end": period_end,
        "applications_used_this_month": used,
        "applications_limit_per_month": limit,
        "remaining_applications_this_month": remaining,
    }


async def enforce_application_limit(db, user_id: str):
    """
    Called from applications module before creating new application.
    Raises HTTPException if FREE limit exceeded.
    """
    info = await get_subscription_info_raw(db, user_id)

    limit = info["applications_limit_per_month"]
    used = info["applications_used_this_month"]
    plan = info["plan"]

    if limit is not None and used >= limit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Free plan limit reached: {limit} applications per month. "
                f"Upgrade to Premium for unlimited applications."
            ),
        )

    return info
