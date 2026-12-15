"""统一合并后字体的垂直度量与关键度量。

fontTools 合并时会取各字体度量的极值（较大的 ascent、较小的 descent），
思源黑体的行高偏大，直接沿用会让终端行距过宽。本脚本按 config/metrics.json
写入最终数值。

用法：
    python build/fix_metrics.py dist/merged.ttf -o dist/merged-fixed.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

from common import load_metrics


def apply_metrics(font: TTFont, metrics: dict) -> None:
    ascender = metrics["ascender"]
    descender = metrics["descender"]
    line_gap = metrics["lineGap"]

    hhea = font["hhea"]
    hhea.ascent = ascender
    hhea.descent = descender
    hhea.lineGap = line_gap

    os2 = font["OS/2"]
    os2.sTypoAscender = ascender
    os2.sTypoDescender = descender
    os2.sTypoLineGap = line_gap
    os2.usWinAscent = max(ascender, 0)
    os2.usWinDescent = abs(min(descender, 0))
    if hasattr(os2, "sCapHeight"):
        os2.sCapHeight = metrics["capHeight"]
    if hasattr(os2, "sxHeight"):
        os2.sxHeight = metrics["xHeight"]

    head = font["head"]
    if hasattr(head, "recalc"):
        head.recalc(font)


def main() -> None:
    parser = argparse.ArgumentParser(description="统一字体度量")
    parser.add_argument("font", type=Path, help="输入字体")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入文件）")
    args = parser.parse_args()

    metrics = load_metrics()
    font = TTFont(args.font)
    apply_metrics(font, metrics)
    output = args.output or args.font
    font.save(output)
    print(f"已输出：{output}")


if __name__ == "__main__":
    main()
