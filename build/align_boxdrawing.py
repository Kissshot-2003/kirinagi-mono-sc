"""把框线与方块字符对齐到行框，避免 TUI 中出现断线。

Iosevka 的框线/方块字符覆盖 -285..965（1250 单位），而雾栀的行框是
-250..1000，高度相同、位置相差 +35。整体平移即可无缝衔接。
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

RANGE_START, RANGE_END = 0x2500, 0x259F  # 框线元素 + 方块元素


def main() -> None:
    parser = argparse.ArgumentParser(description="对齐框线与方块字符到行框")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    args = parser.parse_args()

    font = TTFont(args.font)
    cmap = font.getBestCmap() or {}
    glyf = font["glyf"]
    hhea = font["hhea"]

    vertical_name = cmap.get(0x2502)
    if not vertical_name:
        raise SystemExit("字体缺少 U+2502（│），无法计算对齐偏移。")
    vertical = glyf[vertical_name]
    shift = round(
        ((hhea.ascent - vertical.yMax) + (hhea.descent - vertical.yMin)) / 2
    )
    print(
        f"行框 {hhea.ascent}..{hhea.descent}，框线 {vertical.yMax}..{vertical.yMin}，"
        f"平移 {shift:+d}"
    )

    glyph_set = font.getGlyphSet()
    results = {}
    for codepoint in range(RANGE_START, RANGE_END + 1):
        name = cmap.get(codepoint)
        if not name or name in results:
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        # 先完全展开复合字形，再整体平移，避免组件被重复平移
        recording = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(recording)
        pen = TTGlyphPen(None)
        recording.replay(TransformPen(pen, Transform(1, 0, 0, 1, 0, shift)))
        new_glyph = pen.glyph()
        new_glyph.recalcBounds(glyf)
        results[name] = new_glyph

    for name, glyph in results.items():
        glyf[name] = glyph

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    output = args.output or args.font
    font.save(output)
    print(f"已对齐 {len(results)} 个字形 → {output}")


if __name__ == "__main__":
    main()
