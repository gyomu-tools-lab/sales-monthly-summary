# sales-summary（売上月次集計ツール）

## 概要

毎月、売上データをExcelにコピー＆ペーストして「月×商品」の表を作っている。そんな手作業の転記をなくすための小さなコマンドラインツールです。
売上CSV（日付・商品・金額）を渡すだけで、月×商品の交叉表（合計行・合計列つき）をExcelファイルとして出力し、集計の手間を減らします。
読み取れない行は止まらずにスキップし、行番号と理由を表示するので、データの修正箇所もすぐ分かります。

> **Overview (English)**
> A small command-line tool that turns a sales CSV (date, product, amount) into an Excel cross-tab of month x product, with total row and column.
> It auto-detects UTF-8, UTF-8 with BOM and Shift_JIS (cp932), skips malformed rows while logging line numbers and reasons, and prints a "read / skipped" count.
> Python 3, openpyxl, tested with pytest. All sample data is fictional.

## 出力イメージ

![出力Excelのイメージ](docs/output_example.png)

（表の内容を画像化したイメージです。`sample/sales.csv` を集計した結果。月が行、商品が列、右端と最下行が合計です。表頭は太字、金額は千分位区切り、列幅を内容に合わせて調整します。）

## 使い方

```bash
# 1. 仮想環境を作って依存をインストール
python3 -m venv .venv && source .venv/bin/activate && pip install -e .

# 2. 集計を実行
python -m sales_summary sample/sales.csv -o output/monthly_summary.xlsx

# 3. output/monthly_summary.xlsx をExcelで開く
```

実行すると次のように表示されます。

```
文字コード: UTF-8
読込50件・スキップ0件
出力しました: output/monthly_summary.xlsx
```

オプションは `python -m sales_summary --help` で確認できます（出力先を省略すると、実行したフォルダの `monthly_summary.xlsx` に保存します）。

## 入力形式

- 1行目はヘッダー行で、`日付`・`商品`・`金額` の3列が必要です（列の順序は問いません。他の列があっても無視します）。
- 日付: `2026-01-31`、`2026/1/31`、`2026.01.31`、`2026年1月31日` に対応。
- 金額: 整数。`12,800`（引用符で囲んだカンマ区切り）、`¥12800`、`12800円` も読めます。
- 文字コード: UTF-8 / UTF-8（BOM付き）/ Shift_JIS（cp932）を自動で判別します。

サンプルは `sample/` にあります（すべて架空のデータです）。

| ファイル | 内容 |
|---|---|
| `sales.csv` | UTF-8、正常データ50行 |
| `sales_cp932.csv` | 同じ内容を Shift_JIS(cp932) で保存したもの |
| `sales_with_errors.csv` | 空行・金額が数値でない行・日付が不正な行を含む版 |

サンプルは `python sample/make_sample_data.py` で再生成できます。

## エラー時の動き

| 状況 | 動き |
|---|---|
| 空行、金額が整数でない、日付の形式や値が不正、列数が合わない、商品名が空 | その行だけスキップし、行番号と理由を表示して処理を続行 |
| ファイルが存在しない／空／必要な列がない／有効な行が1件もない | `[エラー]` を表示して終了（終了コード1）。Excelは作りません |
| Windows の場合、出力先のExcelを開いたままで書き込めない | `[エラー]` を表示して終了（終了コード1） |

`sample/sales_with_errors.csv` を処理した例:

```
[警告] 12行目をスキップ: 空行
[警告] 23行目をスキップ: 金額「千二百円」が整数ではありません
[警告] 34行目をスキップ: 日付「2026-13-45」は存在しない日付です
[警告] 45行目をスキップ: 日付「令和8年1月5日」の形式が正しくありません（例: 2026-01-31）
文字コード: UTF-8
読込50件・スキップ4件
```

## 動作環境

- macOS、Python 3.12 で動作確認（openpyxl 3.1 系）。
- 他のOSやPythonのバージョンでの確認は行っていません。

## テスト実行方法

```bash
pip install -r requirements.txt
pytest -q
```

正常な集計金額、3種類の文字コード、不正行のスキップ、空ファイルなどをテストしています。

## ライセンス

MIT License
