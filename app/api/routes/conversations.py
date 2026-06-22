from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import BusinessProfile
from app.models.conversation import ConversationLog
from app.models.faq import FAQ
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ResolveConversationAsFAQRequest,
    ResolveConversationAsFAQResponse,
)


router = APIRouter(
    prefix="/businesses/{business_id}/conversations",
    tags=["Conversations"]
)


def get_business_or_404(business_id: int, db: Session):
    business = db.query(BusinessProfile).filter(BusinessProfile.id == business_id).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business profile not found")

    return business


@router.post("/", response_model=ConversationResponse)
def create_conversation_log(
    business_id: int,
    payload: ConversationCreate,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    conversation = ConversationLog(
        business_id=business_id,
        **payload.model_dump()
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


@router.get("/", response_model=list[ConversationResponse])
def list_conversation_logs(
    business_id: int,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    return (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .order_by(ConversationLog.id.desc())
        .all()
    )


@router.get("/needs-human", response_model=list[ConversationResponse])
def list_conversations_needing_human_review(
    business_id: int,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    return (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .filter(ConversationLog.needs_human_handoff == True)
        .order_by(ConversationLog.id.desc())
        .all()
    )


@router.post("/{conversation_id}/resolve-as-faq", response_model=ResolveConversationAsFAQResponse)
def resolve_conversation_as_faq(
    business_id: int,
    conversation_id: int,
    payload: ResolveConversationAsFAQRequest,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    conversation = (
        db.query(ConversationLog)
        .filter(ConversationLog.business_id == business_id)
        .filter(ConversationLog.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if not conversation.customer_message:
        raise HTTPException(status_code=400, detail="Conversation has no customer question")

    faq = FAQ(
        business_id=business_id,
        question=conversation.customer_message,
        answer=payload.answer,
        category=payload.category,
        is_active=True
    )

    db.add(faq)
    db.flush()

    conversation.agent_response = payload.answer
    conversation.confidence_score = 1.0
    conversation.needs_human_handoff = False
    conversation.status = "resolved_as_faq"

    db.commit()
    db.refresh(faq)
    db.refresh(conversation)

    return ResolveConversationAsFAQResponse(
        conversation_id=conversation.id,
        faq_id=faq.id,
        question=faq.question,
        answer=faq.answer,
        status=conversation.status,
        needs_human_handoff=conversation.needs_human_handoff
    )