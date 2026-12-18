from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FIELD_SPECS = (
    ("product_name", "商品名称", "text"),
    ("specification", "规格", "text"),
    ("unit", "单位", "text"),
    ("quantity", "数量", "number"),
    ("unit_price", "单价", "number"),
    ("freight", "运费", "number"),
    ("payment_term", "账期", "text"),
    ("lead_time", "交期", "text"),
    ("moq", "最小起订量", "text"),
    ("remark", "备注", "text"),
)

_MONEY = Decimal("0.0001")


def is_blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def to_decimal(value) -> Decimal:
    if isinstance(value, str):
        text = value.strip().replace(",", "").replace("，", "").replace("￥", "").replace("元", "")
        if text == "":
            raise ValueError("not a number")
        try:
            number = Decimal(text)
        except InvalidOperation as exc:
            raise ValueError("not a number") from exc
    else:
        try:
            number = Decimal(format(float(value), ".4f"))
        except (TypeError, ValueError) as exc:
            raise ValueError("not a number") from exc
    return number.quantize(_MONEY, rounding=ROUND_HALF_UP)


def parse_text(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float) and value.is_integer():
        text = str(int(value))
    elif isinstance(value, float):
        text = format(value, "f").rstrip("0").rstrip(".")
    elif isinstance(value, int):
        text = str(value)
    else:
        text = str(value).strip()
    text = text.strip()
    return text or None


def warnings_for_values(values: dict) -> list[str]:
    warnings = []
    for attr, label, _kind in FIELD_SPECS:
        if is_blank(values.get(attr)):
            warnings.append(f"缺少{label}")
    return warnings


def values_from_item(item) -> dict:
    return {attr: getattr(item, attr) for attr, _label, _kind in FIELD_SPECS}
