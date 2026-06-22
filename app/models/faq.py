from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey

from app.db.base import Base


class FAQ(Base):
    __tablename__ = "faqs"

    id = Column(Integer, primary_key=True, index=True)

    business_id = Column(Integer, ForeignKey("business_profiles.id"), nullable=False, index=True)

    question = Column(String(500), nullable=False)
    answer = Column(Text, nullable=False)

    category = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True)