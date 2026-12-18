from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackCreate, FeedbackRead

router = APIRouter()


@router.post("", response_model=FeedbackRead)
def create_feedback(body: FeedbackCreate, db: Session = Depends(get_db)) -> Feedback:
    row = Feedback(content=body.content, email=body.email)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
