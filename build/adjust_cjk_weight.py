"""微调汉字轮廓墨量：按轮廓向内等距收缩（侵蚀），让中文与拉丁的灰度更均衡。

原理：用 pathops 给字形轮廓描边，生成宽 2×d 的边界带，再用原轮廓减去边界带，
等价于把字形向内均匀收缩 d 个单位（圆角连接，避免尖角毛刺）。仅作用于汉字子集
（此时字体里只有汉字与全角标点），步进宽度保持不变，同步更新 hmtx 的 lsb。

用法：
    python build/adjust_cjk_weight.py dist/cjk-regular-scaled.ttf --erode 2.5 -o dist/cjk-regular-weighted.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


def erode_glyph(glyph_set, glyph, distance: float):
    """返回侵蚀后的 TrueType 轮廓；若布尔运算失败或完全消失则返回 None。"""
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[glyph].draw(recording)
    path = pathops.Path()
    recording.replay(path.getPen())

    boundary = pathops.Path(path)
    boundary.stroke(
        2 * distance,
        pathops.LineCap.ROUND_CAP,
        pathops.LineJoin.ROUND_JOIN,
        4.0,
    )
    boundary.convertConicsToQuads(0.25)

    try:
        result = pathops.op(path, boundary, pathops.PathOp.DIFFERENCE)
    except Exception:
        try:
            simple = pathops.simplify(path)
            result = pathops.op(simple, boundary, pathops.PathOp.DIFFERENCE)
        except Exception:
            return None

    if result.area <= 0:
        return None

    pen = TTGlyphPen(None)
    result.draw(pen)
    return pen.glyph()


def main() -> None:
    parser = argparse.ArgumentParser(description="按轮廓内缩微调汉字墨量")
    parser.add_argument("font", type=Path, help="输入汉字子集 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    parser.add_argument(
        "--erode",
        type=float,
        default=0.0,
        help="向内收缩距离（字体单位，UPM 1000 下 2.5 约降低 7%% 墨量）",
    )
    args = parser.parse_args()

    if args.erode <= 0:
        print("erode <= 0，跳过墨量调整。")
        if args.output and args.output != args.font:
            font = TTFont(args.font)
            font.save(args.output)
        return

    font = TTFont(args.font)
    glyph_set = font.getGlyphSet()
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_order = list(font.getGlyphOrder())
    processed = 0
    kept_original: list[str] = []
    emptied: list[str] = []

    for name in glyph_order:
        if name == ".notdef":
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        new_glyph = erode_glyph(glyph_set, name, args.erode)
        if new_glyph is None:
            kept_original.append(name)
            continue
        new_glyph.recalcBounds(glyf)
        if new_glyph.numberOfContours == 0:
            emptied.append(name)
            continue
        glyf[name] = new_glyph
        advance, _ = hmtx[name]
        hmtx[name] = (advance, new_glyph.xMin)
        processed += 1

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(
        f"已内缩 {processed} 个字形（erode={args.erode}），"
        f"保留原轮廓 {len(kept_original)} 个，清空保护 {len(emptied)} 个 → {output}"
    )
    if kept_original[:10]:
        print("  保留原轮廓示例：" + ", ".join(kept_original[:10]))


if __name__ == "__main__":
    main()
