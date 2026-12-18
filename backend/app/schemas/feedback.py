import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FeedbackCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    email: str | None = Field(default=None, max_length=255)

    @field_validator("content")
    @classmethod
    def strip_content(cls, value: str) -> str:
        text = value.strip()
        if not text:
            raise ValueError("反馈内容不能为空")
        return text

    @field_validator("email")
    @classmethod
    def strip_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        text = value.strip()
        return text or None


class FeedbackRead(BaseModel):
    id: uuid.UUID
    content: str
    email: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
