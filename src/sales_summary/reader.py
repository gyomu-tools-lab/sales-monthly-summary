"""CSVの読み込み。文字コード判定、行ごとの検証、不正行のスキップを担当する。"""
import csv
import io
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime

from .errors import CsvError

logger = logging.getLogger("sales_summary")

REQUIRED_COLUMNS = ("日付", "商品", "金額")
DATE_PATTERN = re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})")
JP_DATE_PATTERN = re.compile(r"(\d{4})年(\d{1,2})月(\d{1,2})日")
AMOUNT_NOISE = re.compile(r"[,，¥￥円\s]")


@dataclass
class ReadResult:
    records: list[tuple[str, str, int]] = field(default_factory=list)  # (年月 "YYYY-MM", 商品, 金額)
    read_count: int = 0
    skipped: list[tuple[int, str]] = field(default_factory=list)  # (行番号, 理由)
    encoding: str = ""


def decode_bytes(raw: bytes) -> tuple[str, str]:
    """UTF-8（BOM付き含む）→ Shift_JIS(cp932) の順に試す。"""
    for enc in ("utf-8-sig", "cp932"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            continue
    raise CsvError("文字コードを判別できません。UTF-8 または Shift_JIS で保存したCSVを指定してください。")


def parse_date(text: str) -> str:
    s = text.strip()
    m = DATE_PATTERN.fullmatch(s) or JP_DATE_PATTERN.fullmatch(s)
    if not m:
        raise ValueError(f"日付「{s}」の形式が正しくありません（例: 2026-01-31）")
    try:
        d = datetime(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        raise ValueError(f"日付「{s}」は存在しない日付です")
    return d.strftime("%Y-%m")


def parse_amount(text: str) -> int:
    s = AMOUNT_NOISE.sub("", text)
    if not re.fullmatch(r"-?\d+", s):
        raise ValueError(f"金額「{text.strip()}」が整数ではありません")
    return int(s)


def parse_text(text: str) -> ReadResult:
    result = ReadResult()
    reader = csv.reader(io.StringIO(text, newline=""))
    try:
        header = [h.strip() for h in next(reader)]
    except StopIteration:
        raise CsvError("CSVが空です。")
    missing = [c for c in REQUIRED_COLUMNS if c not in header]
    if missing:
        raise CsvError(f"1行目に必要な列がありません: {'・'.join(missing)}（検出した列: {', '.join(header)}）")
    idx = {c: header.index(c) for c in REQUIRED_COLUMNS}

    for fields in reader:
        line = reader.line_num
        if not fields or all(not x.strip() for x in fields):
            result.skipped.append((line, "空行"))
            continue
        try:
            if len(fields) != len(header):
                raise ValueError(f"列数が{len(header)}列のはずが{len(fields)}列あります")
            month = parse_date(fields[idx["日付"]])
            product = fields[idx["商品"]].strip()
            if not product:
                raise ValueError("商品名が空です")
            amount = parse_amount(fields[idx["金額"]])
        except ValueError as e:
            result.skipped.append((line, str(e)))
            continue
        result.records.append((month, product, amount))
        result.read_count += 1
    for line, reason in result.skipped:
        logger.warning("%d行目をスキップ: %s", line, reason)
    return result


def read_csv(path: str) -> ReadResult:
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except FileNotFoundError:
        raise CsvError(f"ファイルが見つかりません: {path}")
    except OSError as e:
        raise CsvError(f"ファイルを開けません: {path}（{e.strerror}）")
    text, enc = decode_bytes(raw)
    result = parse_text(text)
    result.encoding = "UTF-8" if enc == "utf-8-sig" else "Shift_JIS(cp932)"
    return result
