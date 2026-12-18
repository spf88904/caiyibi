from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from app.services.quote_fields import FIELD_SPECS, is_blank, parse_text, to_decimal


class ExcelParseError(Exception):
    pass


@dataclass
class ParsedItem:
    row_index: int
    values: dict
    warnings: list[str]
    raw: dict


@dataclass
class ParsedWorkbook:
    supplier_name: str
    items: list[ParsedItem]
    raw_extracted: dict


def parse_quote_workbook(path: Path, original_filename: str) -> ParsedWorkbook:
    try:
        workbook = load_workbook(filename=str(path), data_only=True, read_only=True)
    except Exception as exc:
        raise ExcelParseError("无法读取 Excel 文件") from exc
    try:
        sheet = workbook.active
        if sheet is None:
            raise ExcelParseError("工作簿没有工作表")
        rows = [list(row) for row in sheet.iter_rows(values_only=True)]
        sheet_name = sheet.title
    finally:
        workbook.close()

    header_index = _find_header_row(rows)
    header_map = _header_map(rows[header_index])
    if "商品名称" not in header_map:
        raise ExcelParseError("未找到表头「商品名称」")

    supplier_name = _supplier_name(rows[:header_index], original_filename)
    items: list[ParsedItem] = []
    raw_rows: list[dict] = []
    for row in rows[header_index + 1 :]:
        if len(items) >= 500:
            break
        parsed = _parse_data_row(row, header_map, len(items) + 1)
        if parsed is None:
            continue
        items.append(parsed)
        raw_rows.append(parsed.raw)

    return ParsedWorkbook(
        supplier_name=supplier_name,
        items=items,
        raw_extracted={
            "supplier_name": supplier_name,
            "sheet": sheet_name,
            "headers": [label for _attr, label, _kind in FIELD_SPECS],
            "rows": raw_rows,
        },
    )


def _find_header_row(rows: list[list]) -> int:
    for index, row in enumerate(rows[:30]):
        labels = [_normalize_header(cell) for cell in row]
        if "商品名称" in labels:
            return index
    raise ExcelParseError("未找到表头「商品名称」")


def _header_map(header_row: list) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for index, cell in enumerate(header_row):
        label = _normalize_header(cell)
        if label and label not in mapping:
            mapping[label] = index
    return mapping


def _supplier_name(rows_before_header: list[list], original_filename: str) -> str:
    texts: list[str] = []
    for row in rows_before_header:
        for cell in row:
            if is_blank(cell):
                continue
            texts.append(str(cell).strip())
    for text in texts:
        for separator in ("：", ":"):
            marker = "供应商" + separator
            if marker in text:
                name = text.split(marker, 1)[1].strip()
                if name:
                    return name
        if text.startswith("供应商"):
            name = text[len("供应商") :].strip(" ：:")
            if name:
                return name
    if texts:
        return texts[0]
    stem = Path(original_filename).stem.strip()
    return stem or "未知供应商"


def _parse_data_row(row: list, header_map: dict[str, int], row_index: int) -> ParsedItem | None:
    values: dict = {}
    warnings: list[str] = []
    raw: dict = {}
    for attr, label, kind in FIELD_SPECS:
        cell = _cell_at(row, header_map.get(label))
        raw[label] = _json_safe(cell)
        if kind == "number":
            if is_blank(cell):
                values[attr] = None
                warnings.append(f"缺少{label}")
                continue
            try:
                values[attr] = to_decimal(cell)
            except ValueError:
                values[attr] = None
                warnings.append(f"{label}格式不正确")
            continue
        text = parse_text(cell)
        values[attr] = text
        if text is None:
            warnings.append(f"缺少{label}")
    if all(is_blank(values[attr]) for attr, _label, _kind in FIELD_SPECS):
        return None
    return ParsedItem(row_index=row_index, values=values, warnings=warnings, raw=raw)


def _cell_at(row: list, index: int | None):
    if index is None or index >= len(row):
        return None
    return row[index]


def _normalize_header(value) -> str:
    if value is None:
        return ""
    return str(value).strip().replace("\n", "")


def _json_safe(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        return float(format(value, ".4f"))
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        return value.isoformat()
    text = str(value).strip()
    return text or None
