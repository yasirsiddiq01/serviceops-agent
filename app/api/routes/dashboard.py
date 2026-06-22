from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import BusinessProfile
from app.models.faq import FAQ
from app.models.conversation import ConversationLog
from app.schemas.dashboard import DashboardSummaryResponse


router = APIRouter(
    prefix="/businesses/{business_id}/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary", response_model=DashboardSummaryResponse)
def get_dashboard_summary(
    business_id: int,
    db: Session = Depends(get_db)
):
    business = db.query(BusinessProfile).filter(BusinessProfile.id == business_id).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business profile not found")

    total_faqs = (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .count()
    )

    active_faqs = (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .filter(FAQ.is_active == True)
        .count()
    )

    inactive_faqs = (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .filter(FAQ.is_active == False)
        .count()
    )

    total_conversations = (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .count()
    )

    answered_conversations = (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .filter(ConversationLog.status == "answered")
        .count()
    )

    needs_human_review = (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .filter(ConversationLog.needs_human_handoff == True)
        .count()
    )

    resolved_as_faq = (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .filter(ConversationLog.status == "resolved_as_faq")
        .count()
    )

    return DashboardSummaryResponse(
        business_id=business.id,
        business_name=business.business_name,
        total_faqs=total_faqs,
        active_faqs=active_faqs,
        inactive_faqs=inactive_faqs,
        total_conversations=total_conversations,
        answered_conversations=answered_conversations,
        needs_human_review=needs_human_review,
        resolved_as_faq=resolved_as_faq
    )