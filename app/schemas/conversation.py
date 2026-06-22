from typing import Optional
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ConversationCreate(BaseModel):
    customer_name: Optional[str] = None
    customer_contact: Optional[str] = None

    customer_message: str
    agent_response: Optional[str] = None

    confidence_score: Optional[float] = None
    needs_human_handoff: bool = False

    status: str = "open"


class ConversationResponse(ConversationCreate):
    id: int
    business_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResolveConversationAsFAQRequest(BaseModel):
    answer: str
    category: Optional[str] = None


class ResolveConversationAsFAQResponse(BaseModel):
    conversation_id: int
    faq_id: int
    question: str
    answer: str
    status: str
    needs_human_handoff: bool