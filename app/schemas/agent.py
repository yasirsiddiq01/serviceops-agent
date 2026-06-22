from typing import Optional
from pydantic import BaseModel


class AgentRequest(BaseModel):
    customer_name: Optional[str] = None
    customer_contact: Optional[str] = None
    message: str


class AgentResponse(BaseModel):
    business_id: int
    customer_message: str
    agent_response: str
    confidence_score: float
    matched_faq_id: Optional[int] = None
    response_source: str
    needs_human_handoff: bool
    conversation_id: int