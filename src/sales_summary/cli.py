import argparse
import logging
import sys

from .errors import CsvError, ToolError
from .reader import read_csv
from .summary import write_xlsx


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python -m sales_summary",
        description="売上CSV（日付・商品・金額）を月×商品で集計し、Excelファイルに出力します。"
                    "文字コード（UTF-8 / UTF-8 BOM付き / Shift_JIS）は自動判別します。"
                    "読み取れない行はスキップし、行番号と理由を表示します。",
    )
    p.add_argument("input", help="入力CSVファイルのパス")
    p.add_argument("-o", "--output", default="monthly_summary.xlsx",
                   help="出力Excelファイルのパス（既定: monthly_summary.xlsx）")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="[警告] %(message)s", stream=sys.stderr)
    try:
        result = read_csv(args.input)
        if not result.records:
            raise CsvError("集計できるデータ行がありません。")
        write_xlsx(result.records, args.output)
    except ToolError as e:
        print(f"[エラー] {e}", file=sys.stderr)
        return 1
    print(f"文字コード: {result.encoding}")
    print(f"読込{result.read_count}件・スキップ{len(result.skipped)}件")
    print(f"出力しました: {args.output}")
    return 0
