from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.compare import router as compare_router
from app.api.feedback import router as feedback_router
from app.api.quotes import quote_items_router, quotes_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models.comparison import ComparisonSession  # noqa: F401
from app.models.feedback import Feedback  # noqa: F401
from app.models.quote import Quote, QuoteItem  # noqa: F401
from app.models.user import User  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="采易比", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(quotes_router, prefix="/api/quotes", tags=["quotes"])
app.include_router(quote_items_router, prefix="/api/quote-items", tags=["quote-items"])
app.include_router(compare_router, prefix="/api/compare", tags=["compare"])
app.include_router(feedback_router, prefix="/api/feedback", tags=["feedback"])
