from __future__ import annotations

from io import BytesIO
from typing import Any

from openpyxl import Workbook


def build_comparison_workbook(result: dict[str, Any]) -> bytes:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "比价结果"

    quotes = result.get("quotes") or []
    suppliers = []
    for quote in quotes:
        name = quote.get("supplier_name") or quote.get("original_filename") or quote.get("id")
        suppliers.append({"id": str(quote.get("id")), "name": name})

    headers = ["比价组"]
    for supplier in suppliers:
        label = supplier["name"]
        headers.extend(
            [
                f"{label}-单价",
                f"{label}-数量",
                f"{label}-运费",
                f"{label}-有效单价",
                f"{label}-账期",
                f"{label}-交期",
                f"{label}-缺失字段",
            ]
        )
    headers.extend(["最优单价供应商", "最优有效单价供应商"])
    sheet.append(headers)

    for group in result.get("groups") or []:
        offers_by_quote = {str(offer.get("quote_id")): offer for offer in group.get("offers") or []}
        row: list[Any] = [group.get("group_name") or ""]
        for supplier in suppliers:
            offer = offers_by_quote.get(supplier["id"])
            if offer is None:
                row.extend(["", "", "", "", "", "", ""])
                continue
            missing = offer.get("missing_fields") or []
            row.extend(
                [
                    offer.get("unit_price"),
                    offer.get("quantity"),
                    offer.get("shipping_cost"),
                    offer.get("effective_unit_price"),
                    offer.get("payment_term") or "",
                    offer.get("lead_time") or "",
                    "；".join(missing),
                ]
            )
        best_unit = group.get("best_by_unit_price") or {}
        best_effective = group.get("best_by_effective_price") or {}
        row.append(best_unit.get("supplier_name") or "")
        row.append(best_effective.get("supplier_name") or "")
        sheet.append(row)

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
