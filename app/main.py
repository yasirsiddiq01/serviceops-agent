from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.businesses import router as businesses_router
from app.api.routes.faqs import router as faqs_router
from app.api.routes.conversations import router as conversations_router
from app.api.routes.agent import router as agent_router
from app.api.routes.dashboard import router as dashboard_router

from app.db.base import Base
from app.db.session import engine

from app.models.business import BusinessProfile
from app.models.faq import FAQ
from app.models.conversation import ConversationLog


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ServiceOps Agent Backend",
    description="Backend API for deployable business operations agents.",
    version="0.1.0"
)

app.include_router(health_router)
app.include_router(businesses_router)
app.include_router(faqs_router)
app.include_router(conversations_router)
app.include_router(agent_router)
app.include_router(dashboard_router)


@app.get("/")
def root():
    return {
        "message": "ServiceOps Agent Backend is running"
    }