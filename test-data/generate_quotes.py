"""生成三份虚构报价单，供阶段 1 验收使用。"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

HEADERS = ["商品名称", "规格", "单位", "数量", "单价", "运费", "账期", "交期", "最小起订量", "备注"]

SCREWS = [
    ("十字盘头机螺钉", "M3×10", "千只"),
    ("内六角圆柱头螺钉", "M4×16", "千只"),
    ("外六角螺栓", "M6×20", "千只"),
]


def build(path: Path, supplier_line: str, data_rows: list[tuple]) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "报价单"
    sheet.append([supplier_line])
    sheet.append(HEADERS)
    for row in data_rows:
        sheet.append(list(row))
    for column in ("E", "F"):
        for cell in sheet[column]:
            if cell.row >= 3 and isinstance(cell.value, (int, float)):
                cell.number_format = "0.00"
    widths = [22, 16, 10, 10, 12, 10, 12, 12, 14, 18]
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)


def screw_rows(prices: list[float], freight: int, lead_time: str | None) -> list[tuple]:
    quantities = [10, 6, 4]
    moqs = [1, 1, 2]
    remarks = ["304不锈钢", "镀锌", "含平垫弹垫"]
    rows = []
    for index, (name, spec, unit) in enumerate(SCREWS):
        rows.append(
            (
                name,
                spec,
                unit,
                quantities[index],
                prices[index],
                freight,
                "30天",
                lead_time,
                moqs[index],
                remarks[index],
            )
        )
    return rows


def main() -> None:
    root = Path(__file__).resolve().parent
    build(
        root / "supplier_a_螺丝.xlsx",
        "供应商：华东紧固件（供应商A）",
        screw_rows([18.5, 26.8, 32.4], freight=50, lead_time="7天"),
    )
    build(
        root / "supplier_b_螺丝.xlsx",
        "供应商：南方标准件（供应商B）",
        screw_rows([17.2, 25.4, 30.6], freight=80, lead_time=None),
    )
    build(
        root / "supplier_c_办公用品.xlsx",
        "供应商：锦程办公（供应商C）",
        [
            ("A4复印纸", "70g 500张/包", "包", 20, 22, 0, "现结", "3天", 5, "得力"),
            ("中性笔", "0.5mm 黑色", "盒", 10, 8.5, 0, "现结", "2天", 1, "12支装"),
            ("抽杆文件夹", "A4", "个", 30, 3.6, 12, "15天", "5天", 10, "蓝色"),
        ],
    )


if __name__ == "__main__":
    main()
