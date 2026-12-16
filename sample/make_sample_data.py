"""架空の売上サンプルCSVを3種類生成する（すべて架空のデータ）。

    python sample/make_sample_data.py

生成物（このスクリプトと同じフォルダ）:
  sales.csv              UTF-8、正常データ50行
  sales_cp932.csv        Shift_JIS(cp932)、同じ内容
  sales_with_errors.csv  UTF-8、不正な行を含む版
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

PRODUCTS = {"ひよこノート": 480, "試作ペン": 220, "ダミー封筒": 1200, "サンプル付箋": 350, "テスト用ファイル": 760}


def make_rows(n=50):
    rnd = random.Random(2026)
    rows = []
    for _ in range(n):
        d = date(2026, 1, 1) + timedelta(days=rnd.randrange(0, 90))
        name = rnd.choice(list(PRODUCTS))
        rows.append((d.isoformat(), name, PRODUCTS[name] * rnd.randint(1, 30)))
    rows.sort()
    return rows


def write_csv(path, rows, encoding="utf-8"):
    with open(path, "w", encoding=encoding, newline="") as f:
        w = csv.writer(f)
        w.writerow(["日付", "商品", "金額"])
        for d, n, amt in rows:
            w.writerow([d, n, f"{amt:,}" if amt >= 10000 else amt])  # 一部はカンマ付き


def main():
    out = Path(__file__).resolve().parent
    rows = make_rows()
    write_csv(out / "sales.csv", rows)
    write_csv(out / "sales_cp932.csv", rows, "cp932")
    bad = [list(r) for r in rows]
    with open(out / "sales_with_errors.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["日付", "商品", "金額"])
        for i, (d, n, amt) in enumerate(rows):
            w.writerow([d, n, amt])
            if i == 9:
                f.write("\n")                          # 空行
            if i == 19:
                w.writerow([d, n, "千二百円"])          # 金額が数値でない
            if i == 29:
                w.writerow(["2026-13-45", n, amt])     # 存在しない日付
            if i == 39:
                w.writerow(["令和8年1月5日", n, amt])   # 日付の形式違い
    print("sales.csv / sales_cp932.csv / sales_with_errors.csv を生成しました")


if __name__ == "__main__":
    main()
