from pydantic import BaseModel, ConfigDict
from typing import Optional


class BusinessProfileCreate(BaseModel):
    business_name: str
    business_type: str

    owner_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    address: Optional[str] = None
    working_hours: Optional[str] = None
    services: Optional[str] = None
    pricing: Optional[str] = None
    policies: Optional[str] = None


class BusinessProfileUpdate(BaseModel):
    business_name: Optional[str] = None
    business_type: Optional[str] = None

    owner_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    address: Optional[str] = None
    working_hours: Optional[str] = None
    services: Optional[str] = None
    pricing: Optional[str] = None
    policies: Optional[str] = None


class BusinessProfileResponse(BusinessProfileCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)