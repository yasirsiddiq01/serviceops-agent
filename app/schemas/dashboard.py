from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    business_id: int
    business_name: str

    total_faqs: int
    active_faqs: int
    inactive_faqs: int

    total_conversations: int
    answered_conversations: int
    needs_human_review: int
    resolved_as_faq: int