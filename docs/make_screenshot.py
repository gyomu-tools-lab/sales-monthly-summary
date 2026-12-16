"""出力Excelの内容を画像（PNG）にする。matplotlib が必要（pip install matplotlib）。

    python docs/make_screenshot.py output/sales.xlsx docs/output_example.png
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import load_workbook

plt.rcParams["font.family"] = ["Hiragino Sans"]


def main(src, dst):
    ws = load_workbook(src).active
    rows = [[f"{c:,}" if isinstance(c, int) else str(c) for c in r] for r in ws.iter_rows(values_only=True)]
    fig, ax = plt.subplots(figsize=(10, 0.5 * len(rows) + 0.6))
    ax.axis("off")
    t = ax.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="right")
    t.auto_set_font_size(False)
    t.set_fontsize(11)
    t.auto_set_column_width(list(range(len(rows[0]))))
    t.scale(1.15, 1.6)
    for (r, c), cell in t.get_celld().items():
        if r == 0 or r == len(rows) - 1:
            cell.set_text_props(fontweight="bold")
            cell.set_facecolor("#D9E1F2")
        if c == len(rows[0]) - 1 and r > 0:
            cell.set_text_props(fontweight="bold")
        if c == 0:
            cell._loc = "center"
    fig.savefig(dst, dpi=130, bbox_inches="tight")


if __name__ == "__main__":
    main(*sys.argv[1:3])
