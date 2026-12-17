"""拉丁细节打磨：小写横向收紧、引号高低对齐。

- 小写字母 a–z：保持 500 步进不变，仅把墨迹绕单元格中线横向放宽 3%，
  收紧两侧留白，让代码主体更紧凑（不是压缩字宽，步进仍为 500）。
- 直引号与弯引号（" ' “ ” ‘ ’）：统一到同一垂直区间 [434, 793]，
  避免小字号下引号高低错落。

用法：
    python build/polish_latin.py dist/KirinagiMonoSC-Regular.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

LOWERCASE = "abcdefghijklmnopqrstuvwxyz"
QUOTE_CODEPOINTS = (0x0022, 0x0027, 0x2018, 0x2019, 0x201C, 0x201D)
QUOTE_TOP = 793
QUOTE_BOTTOM = 434


def decompose(glyph_set, name):
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(recording)
    return recording


def recording_y_bounds(recording) -> tuple[float, float]:
    """从分解后的绘制记录计算真实 y 范围（复合字形表头可能不准）。"""
    ys: list[float] = []
    for operator, args in recording.value:
        if operator in ("moveTo", "lineTo"):
            ys.append(args[0][1])
        elif operator == "qCurveTo":
            ys.extend(point[1] for point in args if point is not None)
        elif operator == "curveTo":
            ys.extend(point[1] for point in args)
    return min(ys), max(ys)


def transformed_glyph(glyph_set, name, transform):
    recording = decompose(glyph_set, name)
    pen = TTGlyphPen(None)
    recording.replay(TransformPen(pen, transform))
    new_glyph = pen.glyph()
    return new_glyph


def main() -> None:
    parser = argparse.ArgumentParser(description="拉丁小写收紧与引号对齐")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    parser.add_argument("--lowercase-scale", type=float, default=1.03, help="小写墨迹横向倍数，默认 1.03")
    args = parser.parse_args()

    font = TTFont(args.font)
    cmap = font.getBestCmap() or {}
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()

    tightened = 0
    if abs(args.lowercase_scale - 1.0) > 1e-9:
        for char in LOWERCASE:
            name = cmap.get(ord(char))
            if not name:
                continue
            glyph = glyf[name]
            if glyph.numberOfContours == 0:
                continue
            advance = hmtx[name][0]
            transform = Transform(
                args.lowercase_scale,
                0,
                0,
                1,
                advance / 2 * (1 - args.lowercase_scale),
                0,
            )
            new_glyph = transformed_glyph(glyph_set, name, transform)
            new_glyph.recalcBounds(glyf)
            glyf[name] = new_glyph
            hmtx[name] = (advance, new_glyph.xMin)
            tightened += 1

    aligned_quotes = 0
    for codepoint in QUOTE_CODEPOINTS:
        name = cmap.get(codepoint)
        if not name:
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        y_min, y_max = recording_y_bounds(decompose(glyph_set, name))
        if y_max == y_min:
            continue
        scale_y = (QUOTE_TOP - QUOTE_BOTTOM) / (y_max - y_min)
        translate_y = QUOTE_BOTTOM - y_min * scale_y
        transform = Transform(1, 0, 0, scale_y, 0, translate_y)
        new_glyph = transformed_glyph(glyph_set, name, transform)
        new_glyph.recalcBounds(glyf)
        glyf[name] = new_glyph
        advance = hmtx[name][0]
        hmtx[name] = (advance, new_glyph.xMin)
        aligned_quotes += 1

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(
        f"已收紧 {tightened} 个小写字母（x{args.lowercase_scale:g}），"
        f"对齐 {aligned_quotes} 个引号到 y={QUOTE_BOTTOM}..{QUOTE_TOP} → {output}"
    )


if __name__ == "__main__":
    main()
