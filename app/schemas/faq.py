from typing import Optional
from pydantic import BaseModel, ConfigDict


class FAQCreate(BaseModel):
    question: str
    answer: str
    category: Optional[str] = None
    is_active: bool = True


class FAQUpdate(BaseModel):
    question: Optional[str] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    is_active: Optional[bool] = None


class FAQResponse(FAQCreate):
    id: int
    business_id: int

    model_config = ConfigDict(from_attributes=True)