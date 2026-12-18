"""展开嵌套复合字形：复合字形只能引用简单字形，避免渲染/打印兼容问题。

Iosevka 的带声调拉丁字母等约 500 个字形存在「复合字形引用复合字形」的嵌套结构。
FontBakery 的 nested_components 检查要求展开；本脚本只展开存在嵌套的复合字形，
其余字形与高级特性保持不动。

用法：
    python build/flatten_nested.py dist/KirinagiMonoSC-Regular.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont


def main() -> None:
    parser = argparse.ArgumentParser(description="展开嵌套复合字形")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    args = parser.parse_args()

    font = TTFont(args.font)
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()
    order = list(font.getGlyphOrder())
    is_composite = {name: glyf[name].isComposite() for name in order}

    flattened = 0
    for name in order:
        glyph = glyf[name]
        if not glyph.isComposite():
            continue
        component_names = [component.glyphName for component in glyph.components]
        if not any(is_composite.get(component, False) for component in component_names):
            continue
        recording = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(recording)
        pen = TTGlyphPen(None)
        recording.replay(pen)
        new_glyph = pen.glyph()
        new_glyph.recalcBounds(glyf)
        glyf[name] = new_glyph
        is_composite[name] = False
        advance, _ = hmtx[name]
        hmtx[name] = (advance, new_glyph.xMin)
        flattened += 1

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)
    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(f"已展开 {flattened} 个嵌套复合字形 → {output}")


if __name__ == "__main__":
    main()
