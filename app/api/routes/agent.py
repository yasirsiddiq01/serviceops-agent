from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import BusinessProfile
from app.models.faq import FAQ
from app.models.conversation import ConversationLog
from app.schemas.agent import AgentRequest, AgentResponse
from app.services.faq_matcher import find_best_faq_match
from app.services.profile_matcher import find_best_profile_answer


router = APIRouter(
    prefix="/businesses/{business_id}/agent",
    tags=["Agent"]
)


@router.post("/respond", response_model=AgentResponse)
def respond_to_customer(
    business_id: int,
    payload: AgentRequest,
    db: Session = Depends(get_db)
):
    business = db.query(BusinessProfile).filter(BusinessProfile.id == business_id).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business profile not found")

    faqs = (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .filter(FAQ.is_active == True)
        .all()
    )

    agent_response = None
    confidence_score = 0.0
    matched_faq_id = None
    needs_human_handoff = True
    status = "needs_human"
    response_source = "human_review"

    # 1. Try active FAQs first
    if faqs:
        best_faq, faq_confidence = find_best_faq_match(payload.message, faqs)

        if best_faq and faq_confidence >= 0.45:
            agent_response = best_faq.answer
            confidence_score = faq_confidence
            matched_faq_id = best_faq.id
            needs_human_handoff = False
            status = "answered"
            response_source = "faq"

    # 2. If FAQ is not strong enough, try business profile
    if agent_response is None:
        profile_answer, profile_confidence, profile_field = find_best_profile_answer(
            payload.message,
            business
        )

        if profile_answer and profile_confidence >= 0.45:
            agent_response = profile_answer
            confidence_score = profile_confidence
            matched_faq_id = None
            needs_human_handoff = False
            status = "answered"
            response_source = f"profile:{profile_field}"

    # 3. If still no answer, send to human review
    if agent_response is None:
        agent_response = (
            "I am not fully sure about the answer to this question. "
            "A human team member should review it."
        )
        confidence_score = 0.0
        matched_faq_id = None
        needs_human_handoff = True
        status = "needs_human"
        response_source = "human_review"

    conversation = ConversationLog(
        business_id=business_id,
        customer_name=payload.customer_name,
        customer_contact=payload.customer_contact,
        customer_message=payload.message,
        agent_response=agent_response,
        confidence_score=confidence_score,
        needs_human_handoff=needs_human_handoff,
        status=status
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return AgentResponse(
        business_id=business_id,
        customer_message=payload.message,
        agent_response=agent_response,
        confidence_score=confidence_score,
        matched_faq_id=matched_faq_id,
        response_source=response_source,
        needs_human_handoff=needs_human_handoff,
        conversation_id=conversation.id
    )