"""按比例缩放字形，不改变水平步进。

用于调整汉字的长宽比：保持 1000 单位的单元格不变，只缩放字的墨迹。
默认以单元格中心和基线为基准。

用法：
    python build/scale_glyphs.py dist/cjk-subset.ttf -o dist/cjk-x94.ttf --scale-x 0.94
    python build/scale_glyphs.py dist/cjk-subset.ttf -o dist/cjk-x94-y104.ttf --scale-x 0.94 --scale-y 1.04
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

CJK_RANGES = [
    (0x3400, 0x4DBF),    # 扩展 A
    (0x4E00, 0x9FFF),    # 基本区
    (0x20000, 0x2FA1F),  # 扩展 B 及以后
]


def is_cjk(codepoint: int) -> bool:
    return any(start <= codepoint <= end for start, end in CJK_RANGES)


def main() -> None:
    parser = argparse.ArgumentParser(description="按比例缩放字形（不改步进）")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", required=True, type=Path, help="输出 TTF")
    parser.add_argument("--scale-x", type=float, default=1.0, help="水平缩放，默认 1.0")
    parser.add_argument("--scale-y", type=float, default=1.0, help="垂直缩放，默认 1.0")
    parser.add_argument("--center-y", type=float, default=0, help="垂直缩放基准，默认基线 0")
    parser.add_argument("--cjk-only", action="store_true", help="只缩放汉字字形，标点保持不变")
    args = parser.parse_args()

    font = TTFont(args.font)
    glyph_set = font.getGlyphSet()
    glyf = font["glyf"]
    hmtx = font["hmtx"]

    allowed = None
    if args.cjk_only:
        cmap = font.getBestCmap() or {}
        allowed = {glyph for cp, glyph in cmap.items() if is_cjk(cp)}

    results = {}
    processed = 0
    for name in font.getGlyphOrder():
        if name == ".notdef":
            continue
        if allowed is not None and name not in allowed:
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        advance = hmtx[name][0]
        transform = Transform(
            args.scale_x,
            0,
            0,
            args.scale_y,
            advance / 2 * (1 - args.scale_x),
            args.center_y * (1 - args.scale_y),
        )
        pen = TTGlyphPen(None)
        glyph_set[name].draw(TransformPen(pen, transform))
        new_glyph = pen.glyph()
        new_glyph.recalcBounds(glyf)
        results[name] = new_glyph
        processed += 1

    for name, glyph in results.items():
        glyf[name] = glyph
        # 缩放后同步更新 hmtx 的左侧边距，否则 glyphSet 会按旧 lsb 偏移绘制
        advance, _ = hmtx[name]
        hmtx[name] = (advance, glyph.xMin)

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    font.save(args.output)
    print(
        f"已处理 {processed} 个字形 → {args.output}"
        f"（scale-x={args.scale_x}, scale-y={args.scale_y}, center-y={args.center_y}）"
    )


if __name__ == "__main__":
    main()
