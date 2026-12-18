import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.comparison import ComparisonSession
from app.models.quote import Quote
from app.models.user import User
from app.schemas.compare import CompareRequest, CompareSessionDetail, CompareSessionSummary
from app.services.compare import build_comparison_result, build_default_alignment
from app.services.compare_export import build_comparison_workbook

router = APIRouter()


@router.post("", response_model=CompareSessionDetail)
def create_comparison(
    body: CompareRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CompareSessionDetail:
    quotes = _load_own_quotes(db, current_user.id, body.quote_ids)
    alignment = body.alignment
    if alignment is None:
        alignment = build_default_alignment(quotes)
    result = build_comparison_result(quotes, alignment)
    session = ComparisonSession(
        user_id=current_user.id,
        quote_ids=list(body.quote_ids),
        result_snapshot=result,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return CompareSessionDetail(
        session_id=session.id,
        quote_ids=session.quote_ids,
        result=session.result_snapshot,
        created_at=session.created_at,
    )


@router.get("", response_model=list[CompareSessionSummary])
def list_comparisons(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[CompareSessionSummary]:
    sessions = db.scalars(
        select(ComparisonSession)
        .where(ComparisonSession.user_id == current_user.id)
        .order_by(ComparisonSession.created_at.desc())
    ).all()
    summaries: list[CompareSessionSummary] = []
    for session in sessions:
        result = session.result_snapshot or {}
        quotes = result.get("quotes") or []
        groups = result.get("groups") or []
        summaries.append(
            CompareSessionSummary(
                id=session.id,
                quote_ids=session.quote_ids,
                supplier_names=[q.get("supplier_name") for q in quotes],
                group_count=len(groups),
                created_at=session.created_at,
            )
        )
    return summaries


@router.get("/{session_id}", response_model=CompareSessionDetail)
def get_comparison(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CompareSessionDetail:
    session = _get_own_session(db, session_id, current_user.id)
    return CompareSessionDetail(
        session_id=session.id,
        quote_ids=session.quote_ids,
        result=session.result_snapshot,
        created_at=session.created_at,
    )


@router.get("/{session_id}/export")
def export_comparison(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    session = _get_own_session(db, session_id, current_user.id)
    content = build_comparison_workbook(session.result_snapshot or {})
    filename = f"compare-{session.id}.xlsx"
    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


def _load_own_quotes(db: Session, user_id: uuid.UUID, quote_ids: list[uuid.UUID]) -> list[Quote]:
    quotes = db.scalars(
        select(Quote)
        .where(Quote.user_id == user_id, Quote.id.in_(quote_ids))
        .options(selectinload(Quote.items))
    ).all()
    by_id = {quote.id: quote for quote in quotes}
    missing = [str(quote_id) for quote_id in quote_ids if quote_id not in by_id]
    if missing:
        raise HTTPException(status_code=404, detail="报价单不存在或不属于当前用户")
    return [by_id[quote_id] for quote_id in quote_ids]


def _get_own_session(db: Session, session_id: uuid.UUID, user_id: uuid.UUID) -> ComparisonSession:
    session = db.scalar(
        select(ComparisonSession).where(
            ComparisonSession.id == session_id,
            ComparisonSession.user_id == user_id,
        )
    )
    if session is None:
        raise HTTPException(status_code=404, detail="比价会话不存在")
    return session
