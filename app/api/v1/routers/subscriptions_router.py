# app/api/v1/routers/subscriptions_router.py
import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongo import get_database
from app.api.v1.routers.auth_router import get_current_user
from app.schemas.auth_schemas import UserPublic
from app.schemas.subscription_schemas import SubscriptionInfoResponse
from app.services.subscription_service import get_subscription_info_raw

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/subscriptions",
    tags=["subscriptions"],
)

SUBSCRIPTIONS_COLLECTION = "subscriptions"


@router.get("/me", response_model=SubscriptionInfoResponse)
async def get_my_subscription(
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    Get current subscription info + usage for logged-in user.
    Primarily for EX_FOUNDER dashboard.
    """
    info = await get_subscription_info_raw(db, current_user.id)
    return SubscriptionInfoResponse(**info)


@router.post("/upgrade", response_model=SubscriptionInfoResponse)
async def upgrade_to_premium(
    db = Depends(get_database),
    current_user: UserPublic = Depends(get_current_user),
):
    """
    MVP: mark current EX_FOUNDER user as PREMIUM.
    In real app, this would be called after successful payment.
    """
    if current_user.role != "EX_FOUNDER":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only ex-founders can upgrade to premium",
        )

    subs_col = db[SUBSCRIPTIONS_COLLECTION]
    now = datetime.utcnow()

    # For MVP, 30-day period; later you can extend/renew via payment webhooks
    period_start = now
    period_end = now + timedelta(days=30)

    await subs_col.update_one(
        {"user_id": current_user.id},
        {
            "$set": {
                "user_id": current_user.id,
                "plan": "PREMIUM",
                "current_period_start": period_start,
                "current_period_end": period_end,
                "updated_at": now,
            },
            "$setOnInsert": {
                "created_at": now,
            },
        },
        upsert=True,
    )

    logger.info(f"User {current_user.id} upgraded to PREMIUM")

    info = await get_subscription_info_raw(db, current_user.id)
    return SubscriptionInfoResponse(**info)
