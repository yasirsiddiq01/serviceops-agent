from sqlalchemy import Column, Integer, String, Text, Float, Boolean, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.db.base import Base


class ConversationLog(Base):
    __tablename__ = "conversation_logs"

    id = Column(Integer, primary_key=True, index=True)

    business_id = Column(Integer, ForeignKey("business_profiles.id"), nullable=False, index=True)

    customer_name = Column(String(150), nullable=True)
    customer_contact = Column(String(150), nullable=True)

    customer_message = Column(Text, nullable=False)
    agent_response = Column(Text, nullable=True)

    confidence_score = Column(Float, nullable=True)
    needs_human_handoff = Column(Boolean, default=False)

    status = Column(String(50), default="open")

    created_at = Column(DateTime(timezone=True), server_default=func.now())