from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from app.models.quote import Quote, QuoteItem
from app.services.quote_fields import is_blank

_MONEY = Decimal("0.0001")
_TRACKED_FIELDS = (
    ("product_name", "商品名称"),
    ("specification", "规格"),
    ("unit", "单位"),
    ("quantity", "数量"),
    ("unit_price", "单价"),
    ("freight", "运费"),
    ("payment_term", "账期"),
    ("lead_time", "交期"),
    ("moq", "最小起订量"),
)


def _as_decimal(value) -> Decimal | None:
    if is_blank(value):
        return None
    if isinstance(value, Decimal):
        return value
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


def _quantize(value: Decimal | None) -> float | None:
    if value is None:
        return None
    return float(value.quantize(_MONEY, rounding=ROUND_HALF_UP))


def shipping_cost_of(item: QuoteItem) -> Decimal | None:
    """阶段 1 字段名为 freight，比价公式中的 shipping_cost 与之对应。"""
    return _as_decimal(item.freight)


def effective_unit_price(unit_price, quantity, shipping_cost) -> Decimal | None:
    price = _as_decimal(unit_price)
    qty = _as_decimal(quantity)
    freight = _as_decimal(shipping_cost)
    if price is None or qty is None:
        return None
    if qty == 0:
        return None
    if freight is None:
        freight = Decimal("0")
    return ((price * qty) + freight) / qty


def missing_fields_of(item: QuoteItem) -> list[str]:
    missing = []
    for attr, label in _TRACKED_FIELDS:
        if is_blank(getattr(item, attr)):
            missing.append(label)
    return missing


def alignment_key(quote_id, item_id) -> str:
    return f"{quote_id}:{item_id}"


def product_match_key(item: QuoteItem) -> str | None:
    name = (item.product_name or "").strip()
    spec = (item.specification or "").strip()
    if not name and not spec:
        return None
    return f"{name}||{spec}"


def build_default_alignment(quotes: list[Quote]) -> dict[str, str]:
    buckets: dict[str, list[tuple[Quote, QuoteItem]]] = {}
    for quote in quotes:
        for item in quote.items:
            key = product_match_key(item)
            if key is None:
                continue
            buckets.setdefault(key, []).append((quote, item))

    alignment: dict[str, str] = {}
    solo_index = 1
    for match_key, pairs in buckets.items():
        quote_ids = {str(quote.id) for quote, _item in pairs}
        name, spec = match_key.split("||", 1)
        label = name if not spec else f"{name} {spec}"
        if len(quote_ids) >= 2:
            group_name = label.strip() or f"比价组-{len(alignment) + 1}"
            for quote, item in pairs:
                alignment[alignment_key(quote.id, item.id)] = group_name
        else:
            for quote, item in pairs:
                alignment[alignment_key(quote.id, item.id)] = f"未对齐-{solo_index}"
                solo_index += 1
    return alignment


def _supplier_label(quote: Quote) -> str:
    return quote.supplier_name or quote.original_filename or str(quote.id)


def _offer_dict(quote: Quote, item: QuoteItem) -> dict[str, Any]:
    unit_price = _as_decimal(item.unit_price)
    quantity = _as_decimal(item.quantity)
    shipping = shipping_cost_of(item)
    effective = effective_unit_price(unit_price, quantity, shipping)
    missing = missing_fields_of(item)
    return {
        "quote_id": str(quote.id),
        "item_id": str(item.id),
        "supplier_name": _supplier_label(quote),
        "product_name": item.product_name,
        "specification": item.specification,
        "unit": item.unit,
        "quantity": _quantize(quantity),
        "unit_price": _quantize(unit_price),
        "shipping_cost": _quantize(shipping),
        "freight": _quantize(shipping),
        "payment_term": item.payment_term,
        "lead_time": item.lead_time,
        "moq": item.moq,
        "remark": item.remark,
        "effective_unit_price": _quantize(effective),
        "missing_fields": missing,
    }


def build_comparison_result(
    quotes: list[Quote],
    alignment: dict[str, str] | None = None,
) -> dict[str, Any]:
    quotes_by_id = {str(quote.id): quote for quote in quotes}
    items_by_key: dict[str, tuple[Quote, QuoteItem]] = {}
    for quote in quotes:
        for item in quote.items:
            items_by_key[alignment_key(quote.id, item.id)] = (quote, item)

    resolved = alignment if alignment is not None else build_default_alignment(quotes)

    groups_map: dict[str, list[dict[str, Any]]] = {}
    for key, group_name in resolved.items():
        pair = items_by_key.get(key)
        if pair is None:
            continue
        quote, item = pair
        if str(quote.id) not in quotes_by_id:
            continue
        groups_map.setdefault(group_name, []).append(_offer_dict(quote, item))

    groups: list[dict[str, Any]] = []
    insights: list[str] = []
    for group_name, offers in groups_map.items():
        best_unit = _pick_best(offers, "unit_price")
        best_effective = _pick_best(offers, "effective_unit_price")
        group = {
            "group_name": group_name,
            "offers": offers,
            "best_by_unit_price": best_unit,
            "best_by_effective_price": best_effective,
        }
        groups.append(group)
        insight = _group_insight(group_name, offers, best_unit, best_effective)
        if insight:
            insights.append(insight)

    groups.sort(key=lambda row: row["group_name"])
    return {
        "quotes": [
            {
                "id": str(quote.id),
                "supplier_name": quote.supplier_name,
                "original_filename": quote.original_filename,
            }
            for quote in quotes
        ],
        "alignment": resolved,
        "groups": groups,
        "insights": insights,
    }


def _pick_best(offers: list[dict[str, Any]], field: str) -> dict[str, Any] | None:
    ranked = []
    for offer in offers:
        value = offer.get(field)
        if value is None:
            continue
        ranked.append((Decimal(str(value)), offer))
    if not ranked:
        return None
    ranked.sort(key=lambda row: row[0])
    best_value, best_offer = ranked[0]
    return {
        "quote_id": best_offer["quote_id"],
        "item_id": best_offer["item_id"],
        "supplier_name": best_offer["supplier_name"],
        "value": float(best_value),
    }


def _group_insight(
    group_name: str,
    offers: list[dict[str, Any]],
    best_unit: dict[str, Any] | None,
    best_effective: dict[str, Any] | None,
) -> str | None:
    notes: list[str] = []
    if best_unit and best_effective and best_unit["quote_id"] != best_effective["quote_id"]:
        notes.append(
            f"{best_unit['supplier_name']} 单价更低，但计入运费后 "
            f"{best_effective['supplier_name']} 有效单价更优"
        )
    for offer in offers:
        missing = offer.get("missing_fields") or []
        if "交期" in missing and best_unit and offer["quote_id"] == best_unit["quote_id"]:
            notes.append(f"{offer['supplier_name']} 单价较低但缺少交期")
        elif "交期" in missing:
            notes.append(f"{offer['supplier_name']} 缺少交期")
    if not notes:
        return None
    seen = set()
    unique = []
    for note in notes:
        if note not in seen:
            seen.add(note)
            unique.append(note)
    return "「" + group_name + "」" + "；".join(unique)
