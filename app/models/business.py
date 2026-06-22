from sqlalchemy import Column, Integer, String, Text
from app.db.base import Base


class BusinessProfile(Base):
    __tablename__ = "business_profiles"

    id = Column(Integer, primary_key=True, index=True)

    business_name = Column(String(150), nullable=False)
    business_type = Column(String(100), nullable=False)

    owner_name = Column(String(150), nullable=True)
    email = Column(String(150), nullable=True)
    phone = Column(String(50), nullable=True)

    address = Column(Text, nullable=True)
    working_hours = Column(Text, nullable=True)
    services = Column(Text, nullable=True)
    pricing = Column(Text, nullable=True)
    policies = Column(Text, nullable=True)