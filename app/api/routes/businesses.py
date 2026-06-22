from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import BusinessProfile
from app.schemas.business import (
    BusinessProfileCreate,
    BusinessProfileUpdate,
    BusinessProfileResponse,
)


router = APIRouter(prefix="/businesses", tags=["Businesses"])


def get_business_or_404(business_id: int, db: Session):
    business = db.query(BusinessProfile).filter(BusinessProfile.id == business_id).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business profile not found")

    return business


@router.post("/", response_model=BusinessProfileResponse)
def create_business_profile(
    payload: BusinessProfileCreate,
    db: Session = Depends(get_db)
):
    business = BusinessProfile(**payload.model_dump())

    db.add(business)
    db.commit()
    db.refresh(business)

    return business


@router.get("/", response_model=list[BusinessProfileResponse])
def list_business_profiles(db: Session = Depends(get_db)):
    return db.query(BusinessProfile).order_by(BusinessProfile.id.desc()).all()


@router.get("/{business_id}", response_model=BusinessProfileResponse)
def get_business_profile(
    business_id: int,
    db: Session = Depends(get_db)
):
    return get_business_or_404(business_id, db)


@router.patch("/{business_id}", response_model=BusinessProfileResponse)
def update_business_profile(
    business_id: int,
    payload: BusinessProfileUpdate,
    db: Session = Depends(get_db)
):
    business = get_business_or_404(business_id, db)

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(business, field, value)

    db.commit()
    db.refresh(business)

    return business