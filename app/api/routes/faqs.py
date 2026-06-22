from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.business import BusinessProfile
from app.models.faq import FAQ
from app.schemas.faq import FAQCreate, FAQUpdate, FAQResponse


router = APIRouter(
    prefix="/businesses/{business_id}/faqs",
    tags=["FAQs"]
)


def get_business_or_404(business_id: int, db: Session):
    business = db.query(BusinessProfile).filter(BusinessProfile.id == business_id).first()

    if not business:
        raise HTTPException(status_code=404, detail="Business profile not found")

    return business


def get_faq_or_404(business_id: int, faq_id: int, db: Session):
    faq = (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .filter(FAQ.id == faq_id)
        .first()
    )

    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")

    return faq


@router.post("/", response_model=FAQResponse)
def create_faq(
    business_id: int,
    payload: FAQCreate,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    faq = FAQ(
        business_id=business_id,
        **payload.model_dump()
    )

    db.add(faq)
    db.commit()
    db.refresh(faq)

    return faq


@router.get("/", response_model=list[FAQResponse])
def list_faqs(
    business_id: int,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)

    return (
        db.query(FAQ)
        .filter(FAQ.business_id == business_id)
        .order_by(FAQ.id.desc())
        .all()
    )


@router.get("/{faq_id}", response_model=FAQResponse)
def get_single_faq(
    business_id: int,
    faq_id: int,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)
    return get_faq_or_404(business_id, faq_id, db)


@router.patch("/{faq_id}", response_model=FAQResponse)
def update_faq(
    business_id: int,
    faq_id: int,
    payload: FAQUpdate,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)
    faq = get_faq_or_404(business_id, faq_id, db)

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(faq, field, value)

    db.commit()
    db.refresh(faq)

    return faq


@router.delete("/{faq_id}", response_model=FAQResponse)
def deactivate_faq(
    business_id: int,
    faq_id: int,
    db: Session = Depends(get_db)
):
    get_business_or_404(business_id, db)
    faq = get_faq_or_404(business_id, faq_id, db)

    faq.is_active = False

    db.commit()
    db.refresh(faq)

    return faq