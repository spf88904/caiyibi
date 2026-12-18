import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.core.config import settings
from app.db.session import get_db
from app.models.quote import Quote, QuoteItem
from app.models.user import User
from app.schemas.quote import QuoteDetail, QuoteItemRead, QuoteItemUpdate, QuoteListItem
from app.services.excel_parser import ExcelParseError, parse_quote_workbook
from app.services.quote_fields import values_from_item, warnings_for_values

quotes_router = APIRouter()
quote_items_router = APIRouter()

_MAX_BYTES = 10 * 1024 * 1024


@quotes_router.post("/upload", response_model=QuoteDetail)
def upload_quote(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Quote:
    original_filename = Path(file.filename or "").name
    if not original_filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="请上传 .xlsx 文件")
    content = file.file.read(_MAX_BYTES + 1)
    if not content:
        raise HTTPException(status_code=400, detail="文件为空")
    if len(content) > _MAX_BYTES:
        raise HTTPException(status_code=400, detail="文件超过 10MB")

    folder = settings.upload_path / str(current_user.id)
    folder.mkdir(parents=True, exist_ok=True)
    stored_path = folder / f"{uuid.uuid4().hex}.xlsx"
    try:
        stored_path.write_bytes(content)
    except OSError:
        raise HTTPException(status_code=500, detail="保存文件失败")

    quote = Quote(
        user_id=current_user.id,
        supplier_name=None,
        original_filename=original_filename,
        stored_path=str(stored_path),
        parse_status="pending",
        raw_extracted=None,
    )
    db.add(quote)
    db.commit()
    db.refresh(quote)

    try:
        parsed = parse_quote_workbook(stored_path, original_filename)
    except ExcelParseError as exc:
        quote.parse_status = "failed"
        quote.raw_extracted = {"error": str(exc)}
        db.commit()
        return _get_own_quote(db, quote.id, current_user.id)

    quote.supplier_name = parsed.supplier_name
    quote.parse_status = "parsed"
    quote.raw_extracted = parsed.raw_extracted
    for item in parsed.items:
        db.add(
            QuoteItem(
                quote_id=quote.id,
                row_index=item.row_index,
                warnings=item.warnings,
                **item.values,
            )
        )
    db.commit()
    return _get_own_quote(db, quote.id, current_user.id)


@quotes_router.get("", response_model=list[QuoteListItem])
def list_quotes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[QuoteListItem]:
    quotes = db.scalars(
        select(Quote)
        .where(Quote.user_id == current_user.id)
        .options(selectinload(Quote.items))
        .order_by(Quote.created_at.desc())
    ).all()
    return [
        QuoteListItem(
            id=quote.id,
            supplier_name=quote.supplier_name,
            original_filename=quote.original_filename,
            parse_status=quote.parse_status,
            created_at=quote.created_at,
            item_count=len(quote.items),
        )
        for quote in quotes
    ]


@quotes_router.get("/{quote_id}", response_model=QuoteDetail)
def get_quote(
    quote_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Quote:
    return _get_own_quote(db, quote_id, current_user.id)


@quote_items_router.patch("/{item_id}", response_model=QuoteItemRead)
def update_quote_item(
    item_id: uuid.UUID,
    body: QuoteItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> QuoteItem:
    item = db.scalar(
        select(QuoteItem)
        .join(Quote, QuoteItem.quote_id == Quote.id)
        .where(QuoteItem.id == item_id, Quote.user_id == current_user.id)
    )
    if item is None:
        raise HTTPException(status_code=404, detail="报价明细不存在")
    changes = body.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(item, key, value)
    item.warnings = warnings_for_values(values_from_item(item))
    db.commit()
    db.refresh(item)
    return item


def _get_own_quote(db: Session, quote_id: uuid.UUID, user_id: uuid.UUID) -> Quote:
    quote = db.scalar(
        select(Quote)
        .where(Quote.id == quote_id, Quote.user_id == user_id)
        .options(selectinload(Quote.items))
    )
    if quote is None:
        raise HTTPException(status_code=404, detail="报价单不存在")
    return quote
