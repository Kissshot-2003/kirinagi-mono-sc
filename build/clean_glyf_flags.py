"""清理 glyf 表中不合规的 OVERLAP_SIMPLE 标志，确保浏览器 OTS 校验通过。

OpenType 规范规定：简单字形的 bit 6（OVERLAP_SIMPLE）只能出现在第一个标志字节上。
fontTools 合并字体会展开重复标志，可能把该位写到后续点上，Chromium 的 OTS
会报 "Bad glyph flag (...), bit 6 must be set to zero for flag 1" 并拒绝字体。

用法：
    python build/clean_glyf_flags.py dist/KirinagiMonoSC-Regular.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

OVERLAP_SIMPLE = 0x40


def clean_overlap_flags(font: TTFont) -> int:
    """只在每个简单字形的第一个点上保留 OVERLAP_SIMPLE，返回修复的字形数。"""
    glyf = font["glyf"]
    fixed = 0
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        flags = glyph.flags
        if len(flags) == 0:
            continue
        has_overlap = any(flag & OVERLAP_SIMPLE for flag in flags)
        if not has_overlap:
            continue
        changed = False
        for index in range(1, len(flags)):
            if flags[index] & OVERLAP_SIMPLE:
                flags[index] &= ~OVERLAP_SIMPLE
                changed = True
        if not (flags[0] & OVERLAP_SIMPLE):
            flags[0] |= OVERLAP_SIMPLE
            changed = True
        if changed:
            fixed += 1
    return fixed


def main() -> None:
    parser = argparse.ArgumentParser(description="清理 OVERLAP_SIMPLE 标志")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    args = parser.parse_args()

    font = TTFont(args.font)
    fixed = clean_overlap_flags(font)
    output = args.output or args.font
    font.save(output)
    print(f"已修复 {fixed} 个字形的 OVERLAP_SIMPLE 标志 → {output}")


if __name__ == "__main__":
    main()
