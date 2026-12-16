import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

from sales_summary.cli import main
from sales_summary.reader import CsvError, parse_text, read_csv

CSV = "日付,商品,金額\n2026-01-05,ペン,1000\n2026/01/20,ペン,\"2,500\"\n2026-01-21,ノート,300\n2026-02-03,ペン,700\n"


def run(tmp_path, content, encoding="utf-8"):
    src = tmp_path / "in.csv"
    src.write_bytes(content.encode(encoding) if isinstance(content, str) else content)
    out = tmp_path / "out.xlsx"
    code = main([str(src), "-o", str(out)])
    return code, out


def test_summary_amounts(tmp_path):
    code, out = run(tmp_path, CSV)
    assert code == 0
    ws = load_workbook(out).active
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    assert rows[0] == ["月", "ノート", "ペン", "合計"]
    assert rows[1] == ["2026-01", 300, 3500, 3800]
    assert rows[2] == ["2026-02", 0, 700, 700]
    assert rows[3] == ["合計", 300, 4200, 4500]
    assert ws["A1"].font.bold and ws["B2"].number_format == "#,##0"


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig", "cp932"])
def test_encodings(tmp_path, encoding):
    code, out = run(tmp_path, CSV, encoding)
    assert code == 0
    assert load_workbook(out).active["D4"].value == 4500


def test_bad_rows_skipped_with_line_numbers(tmp_path, capsys, caplog):
    text = CSV + "\n2026-02-10,ペン,abc\n2026-99-99,ペン,100\n2026-02-11,ペン,100,余分\n"
    code, out = run(tmp_path, text)
    assert code == 0
    assert "読込4件・スキップ4件" in capsys.readouterr().out
    result = parse_text(text)
    assert [ln for ln, _ in result.skipped] == [6, 7, 8, 9]
    assert load_workbook(out).active["D4"].value == 4500


def test_empty_file(tmp_path, capsys):
    code, out = run(tmp_path, "")
    assert code == 1 and not out.exists()
    assert "空" in capsys.readouterr().err


def test_header_only_and_missing_column(tmp_path):
    assert run(tmp_path, "日付,商品,金額\n")[0] == 1
    assert run(tmp_path, "日付,商品\n2026-01-01,ペン\n")[0] == 1


def test_missing_file():
    with pytest.raises(CsvError):
        read_csv("no_such_file.csv")


def test_module_help():
    r = subprocess.run([sys.executable, "-m", "sales_summary", "--help"], capture_output=True, text=True,
                       env={"PYTHONPATH": str(Path(__file__).resolve().parents[1] / "src")})
    assert r.returncode == 0 and "月×商品" in r.stdout
