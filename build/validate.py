"""检查构建产物的度量、命名与网格对齐。

用法：
    python build/validate.py dist/KirinagiMonoSC-Regular.ttf

不传路径时自动检查 dist/ 下的第一个字体文件。
"""
from __future__ import annotations

import argparse
import sys
import unicodedata
from pathlib import Path

from fontTools.ttLib import TTFont

from common import DIST_DIR, load_metrics, load_names

CJK_RANGES = [
    (0x3400, 0x4DBF),    # 扩展 A
    (0x4E00, 0x9FFF),    # 基本区
    (0x20000, 0x2FA1F),  # 扩展 B 及以后
]
FULLWIDTH_RANGES = [
    (0x3000, 0x303F),    # 中日韩标点
    (0xFF01, 0xFF60),    # 全角形式
]
HALFWIDTH_RANGES = [
    (0xFF61, 0xFFDC),    # 半角片假名等
]

# 用户可见的字体身份与描述字段，不能残留基础字体的保留名（版权与许可证字段除外）
IDENTITY_NAME_IDS = {1, 2, 3, 4, 6, 8, 9, 10, 16, 17, 18, 21, 22}
RESERVED_NAMES = ("Source", "Iosevka", "Noto", "Glow")
MAX_REPORTED_WIDTH_ERRORS = 40


def in_ranges(codepoint: int, ranges: list[tuple[int, int]]) -> bool:
    return any(start <= codepoint <= end for start, end in ranges)


def check_widths(font: TTFont, metrics: dict) -> list[str]:
    errors: list[str] = []
    cmap = font.getBestCmap() or {}
    counts = {"latin": 0, "cjk": 0, "fullwidth": 0, "halfwidth": 0}

    for codepoint, glyph_name in sorted(cmap.items()):
        # 组合类字符（声调符号、变音符等）允许零宽或窄宽，不参与网格检查
        if unicodedata.category(chr(codepoint)).startswith("M"):
            continue

        width = font["hmtx"][glyph_name][0]
        expected = None
        kind = ""

        if 0x20 <= codepoint <= 0x7E:
            expected, kind = metrics["latinAdvance"], "latin"
        elif in_ranges(codepoint, CJK_RANGES):
            expected, kind = metrics["cjkAdvance"], "cjk"
        elif in_ranges(codepoint, FULLWIDTH_RANGES):
            expected, kind = metrics["cjkAdvance"], "fullwidth"
        elif in_ranges(codepoint, HALFWIDTH_RANGES):
            expected, kind = metrics["halfwidthAdvance"], "halfwidth"

        if expected is None:
            continue

        counts[kind] += 1
        if width != expected and len(errors) < MAX_REPORTED_WIDTH_ERRORS:
            errors.append(
                f"U+{codepoint:04X} {glyph_name}: 宽度 {width}，应为 {expected}（{kind}）"
            )

    print("  网格统计：" + "，".join(f"{key}={value}" for key, value in counts.items()))
    return errors


def check_box_drawing(font: TTFont) -> list[str]:
    """框线与方块字符必须覆盖整个行框，否则 TUI 会出现断线。"""
    if "glyf" not in font:
        return []
    errors: list[str] = []
    cmap = font.getBestCmap() or {}
    hhea = font["hhea"]

    vertical = cmap.get(0x2502)
    if vertical:
        glyph = font["glyf"][vertical]
        if glyph.yMin > hhea.descent or glyph.yMax < hhea.ascent:
            errors.append(
                f"框线竖线未覆盖行框：{glyph.yMin}..{glyph.yMax}，"
                f"应为 {hhea.descent}..{hhea.ascent}"
            )

    horizontal = cmap.get(0x2500)
    if horizontal:
        glyph = font["glyf"][horizontal]
        advance = font["hmtx"][horizontal][0]
        if glyph.xMin > 0 or glyph.xMax < advance:
            errors.append(
                f"框线横线未铺满单元格：{glyph.xMin}..{glyph.xMax}，单元格宽 {advance}"
            )
    return errors


def check_cjk_centering(font: TTFont) -> list[str]:
    """汉字的 hmtx 左侧边距必须等于 xMin，否则渲染器会二次偏移导致整体不居中。"""
    if "glyf" not in font:
        return []
    errors: list[str] = []
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    cmap = font.getBestCmap() or {}
    for codepoint, glyph_name in sorted(cmap.items()):
        if not (0x3400 <= codepoint <= 0x4DBF or 0x4E00 <= codepoint <= 0x9FFF):
            continue
        glyph = glyf[glyph_name]
        if glyph.numberOfContours <= 0:
            continue
        if hmtx[glyph_name][1] != glyph.xMin:
            errors.append(
                f"汉字 {glyph_name} 的 hmtx lsb={hmtx[glyph_name][1]} 与 xMin={glyph.xMin} 不一致"
            )
            if len(errors) >= 5:
                break
    return errors


def check_glyf_flags(font: TTFont) -> list[str]:
    """OVERLAP_SIMPLE（bit 6）只能出现在字形第一个点上，否则浏览器 OTS 会拒绝。"""
    if "glyf" not in font:
        return []
    errors: list[str] = []
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        flags = glyph.flags
        for index in range(1, len(flags)):
            if flags[index] & 0x40:
                errors.append(
                    f"字形 {name} 第 {index} 个点带 OVERLAP_SIMPLE，浏览器 OTS 会拒绝字体"
                )
                break
        if len(errors) >= 5:
            break
    return errors


def check_names(font: TTFont, names: dict) -> list[str]:
    errors: list[str] = []
    name_table = font["name"]
    primary_values: list[str] = []
    description_zh: str | None = None

    for record in name_table.names:
        if record.nameID not in IDENTITY_NAME_IDS:
            continue
        try:
            value = record.toUnicode()
        except UnicodeDecodeError:
            continue
        if record.nameID in {1, 2, 3, 4, 6, 16, 17}:
            primary_values.append(value)
        if record.nameID == 10 and record.langID == 0x804:
            description_zh = value
        lowered = value.lower()
        for reserved in RESERVED_NAMES:
            if reserved.lower() in lowered:
                errors.append(
                    f"nameID {record.nameID} 仍包含保留名“{reserved}”：{value}"
                )

    joined = " ".join(primary_values)
    if names["familyEn"] not in joined and names["familyZh"] not in joined:
        errors.append(f"未找到家族名“{names['familyEn']}”或“{names['familyZh']}”")

    # WWS 名称（nameID 21/22）若存在，必须与家族名一致，避免被识别成基础字体
    wws_family = name_table.getName(21, 3, 1, 0x409)
    if wws_family is not None:
        try:
            if wws_family.toUnicode() != names["familyEn"]:
                errors.append(f"nameID 21 WWS Family 应为 {names['familyEn']!r}，实际为 {wws_family.toUnicode()!r}")
        except UnicodeDecodeError:
            pass

    descriptor = names.get("descriptorZh")
    if descriptor and (description_zh is None or descriptor not in description_zh):
        errors.append(f"中文描述（nameID 10）缺少风格描述“{descriptor}”")

    extra_ids = sorted({record.nameID for record in name_table.names if record.nameID >= 256})
    if extra_ids:
        errors.append(f"name 表仍含字体特定样式名记录（nameID {extra_ids}），可能引用其他字体名")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="检查字体度量、命名与网格对齐")
    parser.add_argument("font", nargs="?", type=Path, help="字体文件（默认取 dist/ 下第一个）")
    args = parser.parse_args()

    font_path = args.font
    if font_path is None:
        candidates = sorted(DIST_DIR.glob("*.ttf")) + sorted(DIST_DIR.glob("*.otf"))
        if not candidates:
            print("dist/ 下没有字体文件，请先构建。", file=sys.stderr)
            return 2
        font_path = candidates[0]

    metrics = load_metrics()
    names = load_names()
    font = TTFont(font_path)

    print(f"检查：{font_path}")
    print(f"  字形数：{len(font.getGlyphOrder())}")
    print(f"  码位数：{len(font.getBestCmap() or {})}")

    errors: list[str] = []
    if font["head"].unitsPerEm != metrics["unitsPerEm"]:
        errors.append(
            f"unitsPerEm = {font['head'].unitsPerEm}，应为 {metrics['unitsPerEm']}"
        )
    errors += check_widths(font, metrics)
    errors += check_box_drawing(font)
    errors += check_cjk_centering(font)
    errors += check_glyf_flags(font)
    errors += check_names(font, names)

    if errors:
        print(f"\n发现 {len(errors)} 个问题：")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("\n通过：度量、命名与网格对齐检查均无问题。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
