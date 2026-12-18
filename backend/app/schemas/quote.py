import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, field_serializer, field_validator

from app.services.quote_fields import is_blank, to_decimal


class QuoteItemUpdate(BaseModel):
    product_name: str | None = None
    specification: str | None = None
    unit: str | None = None
    quantity: Decimal | None = None
    unit_price: Decimal | None = None
    freight: Decimal | None = None
    payment_term: str | None = None
    lead_time: str | None = None
    moq: str | None = None
    remark: str | None = None

    @field_validator("quantity", "unit_price", "freight", mode="before")
    @classmethod
    def validate_decimal(cls, value):
        if is_blank(value):
            return None
        return to_decimal(value)

    @field_validator("product_name", "specification", "unit", "payment_term", "lead_time", "moq", "remark")
    @classmethod
    def strip_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        text = value.strip()
        return text or None


class QuoteItemRead(BaseModel):
    id: uuid.UUID
    row_index: int
    product_name: str | None
    specification: str | None
    unit: str | None
    quantity: Decimal | None
    unit_price: Decimal | None
    freight: Decimal | None
    payment_term: str | None
    lead_time: str | None
    moq: str | None
    remark: str | None
    warnings: list[str]

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("quantity", "unit_price", "freight")
    def serialize_decimal(self, value: Decimal | None) -> float | None:
        if value is None:
            return None
        return float(value)


class QuoteRead(BaseModel):
    id: uuid.UUID
    supplier_name: str | None
    original_filename: str
    parse_status: str
    raw_extracted: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class QuoteDetail(QuoteRead):
    items: list[QuoteItemRead]


class QuoteListItem(BaseModel):
    id: uuid.UUID
    supplier_name: str | None
    original_filename: str
    parse_status: str
    created_at: datetime
    item_count: int
