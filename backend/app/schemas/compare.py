import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CompareRequest(BaseModel):
    quote_ids: list[uuid.UUID] = Field(min_length=2, max_length=3)
    alignment: dict[str, str] | None = None

    @field_validator("quote_ids")
    @classmethod
    def unique_quote_ids(cls, value: list[uuid.UUID]) -> list[uuid.UUID]:
        if len(set(value)) != len(value):
            raise ValueError("quote_ids 不能重复")
        return value


class CompareSessionSummary(BaseModel):
    id: uuid.UUID
    quote_ids: list[uuid.UUID]
    supplier_names: list[str | None] = []
    group_count: int = 0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CompareSessionDetail(BaseModel):
    session_id: uuid.UUID
    quote_ids: list[uuid.UUID]
    result: dict[str, Any]
    created_at: datetime
