"""月×商品の集計とExcel出力。"""
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .errors import SummaryError


def aggregate(
    records: Iterable[tuple[str, str, int]],
) -> tuple[list[str], list[str], dict[tuple[str, str], int]]:
    """(月, 商品, 金額) の一覧から (月のリスト, 商品のリスト, {(月, 商品): 合計}) を返す。"""
    totals = defaultdict(int)
    for month, product, amount in records:
        totals[(month, product)] += amount
    months = sorted({m for m, _ in totals})
    products = sorted({p for _, p in totals})
    return months, products, dict(totals)


def _display_width(s: str) -> int:
    return sum(2 if ord(c) > 0x7F else 1 for c in s)


def write_xlsx(records: Iterable[tuple[str, str, int]], path: str | Path) -> None:
    months, products, totals = aggregate(records)
    wb = Workbook()
    ws = wb.active
    ws.title = "月次集計"
    bold = Font(bold=True)
    head_fill = PatternFill("solid", fgColor="D9E1F2")

    ws.append(["月", *products, "合計"])
    for month in months:
        row = [totals.get((month, p), 0) for p in products]
        ws.append([month, *row, sum(row)])
    col_sums = [sum(totals.get((m, p), 0) for m in months) for p in products]
    ws.append(["合計", *col_sums, sum(col_sums)])

    last_row, last_col = ws.max_row, ws.max_column
    for c in ws[1]:
        c.font = bold
        c.fill = head_fill
        c.alignment = Alignment(horizontal="center")
    for c in ws[last_row]:
        c.font = bold
        c.fill = head_fill
    for r in range(2, last_row + 1):
        ws.cell(r, last_col).font = bold
        for col in range(2, last_col + 1):
            ws.cell(r, col).number_format = "#,##0"
    for col in range(1, last_col + 1):
        width = max(_display_width(str(ws.cell(r, col).value)) for r in range(1, last_row + 1))
        ws.column_dimensions[get_column_letter(col)].width = max(width + 3, 10)
    ws.freeze_panes = "B2"
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        wb.save(path)
    except PermissionError:
        raise SummaryError(f"出力ファイルに書き込めません: {path}（Excelで開いている場合は閉じてください）")
    except OSError as e:
        raise SummaryError(f"出力ファイルを保存できません: {path}（{e.strerror}）")
