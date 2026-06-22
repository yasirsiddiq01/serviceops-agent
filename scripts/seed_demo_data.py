import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))



from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.models.business import BusinessProfile
from app.models.faq import FAQ
from app.models.conversation import ConversationLog


DEMO_BUSINESS_ID = 1


def create_tables():
    Base.metadata.create_all(bind=engine)


def seed_business(db):
    business = (
        db.query(BusinessProfile)
        .filter(BusinessProfile.id == DEMO_BUSINESS_ID)
        .first()
    )

    if business is None:
        business = BusinessProfile(id=DEMO_BUSINESS_ID)
        db.add(business)

    business.business_name = "Fiaz Driving School"
    business.business_type = "Driving School"
    business.owner_name = "Fiaz"
    business.email = "fiaz@example.com"
    business.phone = "+44 7000 000000"
    business.address = "Demo address for Fiaz Driving School"

    business.working_hours = (
        "Monday to Friday, 9 AM to 7 PM. "
        "Saturday, 10 AM to 4 PM."
    )

    business.pricing = (
        "£35 per hour. £330 for a 10-hour package. "
        "Payment is required before each lesson."
    )

    business.services = (
        "Manual driving lessons, automatic driving lessons, "
        "refresher lessons."
    )

    business.policies = (
        "Customers must cancel at least 24 hours before the lesson. "
        "Late cancellations may lose the deposit."
    )

    db.commit()
    db.refresh(business)

    return business


def upsert_faq(db, business_id, question, answer, category, is_active=True):
    faq = (
        db.query(FAQ)
        .filter(
            FAQ.business_id == business_id,
            FAQ.question == question
        )
        .first()
    )

    if faq is None:
        faq = FAQ(
            business_id=business_id,
            question=question
        )
        db.add(faq)

    faq.answer = answer
    faq.category = category
    faq.is_active = is_active

    db.commit()
    db.refresh(faq)

    return faq


def seed_faqs(db, business_id):
    demo_faqs = [
        {
            "question": "Do you offer manual driving lessons?",
            "answer": "Yes, we offer manual driving lessons.",
            "category": "services",
            "is_active": True,
        },
        {
            "question": "Do you offer automatic driving lessons?",
            "answer": "Yes, we offer automatic driving lessons.",
            "category": "services",
            "is_active": True,
        },
        {
            "question": "How much is one driving lesson?",
            "answer": "One driving lesson costs £35 per hour.",
            "category": "pricing",
            "is_active": True,
        },
        {
            "question": "What is your cancellation policy?",
            "answer": (
                "Customers must cancel at least 24 hours before the lesson. "
                "Late cancellations may lose the deposit."
            ),
            "category": "policies",
            "is_active": True,
        },
        {
            "question": "Do you offer old weekend-only packages?",
            "answer": "This old package is no longer available.",
            "category": "inactive_demo",
            "is_active": False,
        },
    ]

    for item in demo_faqs:
        upsert_faq(
            db=db,
            business_id=business_id,
            question=item["question"],
            answer=item["answer"],
            category=item["category"],
            is_active=item["is_active"],
        )


def add_conversation_if_missing(
    db,
    business_id,
    customer_name,
    customer_contact,
    customer_message,
    agent_response,
    confidence_score,
    needs_human_handoff,
    status,
):
    existing = (
        db.query(ConversationLog)
        .filter(
            ConversationLog.business_id == business_id,
            ConversationLog.customer_contact == customer_contact,
            ConversationLog.customer_message == customer_message,
        )
        .first()
    )

    if existing is not None:
        return existing

    conversation = ConversationLog(
        business_id=business_id,
        customer_name=customer_name,
        customer_contact=customer_contact,
        customer_message=customer_message,
        agent_response=agent_response,
        confidence_score=confidence_score,
        needs_human_handoff=needs_human_handoff,
        status=status,
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def seed_conversations(db, business_id):
    add_conversation_if_missing(
        db=db,
        business_id=business_id,
        customer_name="Sara",
        customer_contact="seed-demo-sara@example.com",
        customer_message="Do you have a 10-hour package?",
        agent_response=(
            "Pricing: £35 per hour. £330 for a 10-hour package. "
            "Payment is required before each lesson."
        ),
        confidence_score=0.74,
        needs_human_handoff=False,
        status="answered",
    )

    add_conversation_if_missing(
        db=db,
        business_id=business_id,
        customer_name="Ali",
        customer_contact="seed-demo-ali@example.com",
        customer_message="Can I pay in installments after passing the test?",
        agent_response=(
            "I do not have enough verified information to answer this. "
            "A human should review this question."
        ),
        confidence_score=0.2,
        needs_human_handoff=True,
        status="open",
    )

    add_conversation_if_missing(
        db=db,
        business_id=business_id,
        customer_name="Mina",
        customer_contact="seed-demo-mina@example.com",
        customer_message="Do you offer refresher lessons?",
        agent_response="Yes, refresher lessons are available.",
        confidence_score=0.8,
        needs_human_handoff=False,
        status="resolved_as_faq",
    )


def main():
    create_tables()

    db = SessionLocal()

    try:
        business = seed_business(db)
        seed_faqs(db, business.id)
        seed_conversations(db, business.id)

        print("Demo data seeded successfully.")
        print(f"Business ID: {business.id}")
        print(f"Business name: {business.business_name}")

    finally:
        db.close()


if __name__ == "__main__":
    main()