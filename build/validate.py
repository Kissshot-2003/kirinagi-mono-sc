"""检查构建产物的度量、命名与网格对齐。

用法：
    python build/validate.py dist/KirinagiMonoSC-Regular.ttf

不传路径时自动检查 dist/ 下的第一个字体文件。
"""
from __future__ import annotations

import argparse
import statistics
import sys
import unicodedata
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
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


def is_ignored_mark(codepoint: int) -> bool:
    return unicodedata.category(chr(codepoint)).startswith("M")


def check_glyph_bounds(font: TTFont, metrics: dict) -> list[str]:
    """汉字、全角标点、框线与方块元素不得越出各自墨迹格。"""
    errors: list[str] = []
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    hhea = font["hhea"]
    cmap = font.getBestCmap() or {}

    for codepoint, name in sorted(cmap.items()):
        if is_ignored_mark(codepoint):
            continue
        in_scope = (
            in_ranges(codepoint, CJK_RANGES)
            or in_ranges(codepoint, FULLWIDTH_RANGES)
            or 0x2500 <= codepoint <= 0x259F
        )
        if not in_scope:
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        advance = hmtx[name][0]
        if glyph.xMin < 0 or glyph.xMax > advance:
            errors.append(
                f"U+{codepoint:04X} 横向越出 {advance} 墨迹格：x={glyph.xMin}..{glyph.xMax}"
            )
        if glyph.yMin < hhea.descent or glyph.yMax > hhea.ascent:
            errors.append(
                f"U+{codepoint:04X} 纵向越出行框 {hhea.descent}..{hhea.ascent}："
                f"y={glyph.yMin}..{glyph.yMax}"
            )
        if len(errors) >= MAX_REPORTED_WIDTH_ERRORS:
            break
    return errors


def check_cjk_centers(font: TTFont, tolerance: float = 1.0) -> list[str]:
    """8105 个通用规范汉字的包围盒中心均值必须回到 (500, 375)。"""
    errors: list[str] = []
    glyf = font["glyf"]
    cmap = font.getBestCmap() or {}
    centers_x: list[float] = []
    centers_y: list[float] = []
    for codepoint, name in cmap.items():
        if not in_ranges(codepoint, CJK_RANGES):
            continue
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        centers_x.append((glyph.xMin + glyph.xMax) / 2)
        centers_y.append((glyph.yMin + glyph.yMax) / 2)
    if not centers_x:
        return ["字体中没有汉字，无法校验居中"]
    mean_x = statistics.mean(centers_x)
    mean_y = statistics.mean(centers_y)
    if abs(mean_x - 500) > tolerance:
        errors.append(f"汉字中心均值 x={mean_x:.2f}，偏离网格中心 500 超过 ±{tolerance}")
    if abs(mean_y - 375) > tolerance:
        errors.append(f"汉字中心均值 y={mean_y:.2f}，偏离网格中心 375 超过 ±{tolerance}")
    print(
        f"  汉字居中：x={mean_x:.2f}（σ={statistics.pstdev(centers_x):.1f}），"
        f"y={mean_y:.2f}（σ={statistics.pstdev(centers_y):.1f}）"
    )
    return errors


def check_box_metrics(font: TTFont, metrics: dict, style: str) -> list[str]:
    """框线规范：浅/粗/双线厚度统一，四角圆弧与对角线不越界。"""
    errors: list[str] = []
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    cmap = font.getBestCmap() or {}
    box = metrics["box"]
    try:
        light = float(box["lightThickness"][style])
        heavy = float(box["heavyThickness"][style])
    except KeyError:
        return [f"metrics.json 缺少字重 {style!r} 的框线厚度配置"]
    gap = float(box["doubleGap"])
    cx, cy = float(box.get("centerX", 250)), float(box.get("centerY", 375))
    x0, x1, y0, y1 = 0.0, 500.0, -250.0, 1000.0

    def bbox(codepoint: int):
        name = cmap.get(codepoint)
        if not name:
            return None
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            return None
        return (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax, hmtx[name][0], glyph.numberOfContours)

    def expect(codepoint: int, expected: tuple, label: str) -> None:
        actual = bbox(codepoint)
        if actual is None:
            errors.append(f"缺少框线字符 U+{codepoint:04X}（{label}）")
            return
        got = actual[:4]
        if tuple(round(value, 2) for value in got) != tuple(round(value, 2) for value in expected):
            errors.append(f"{label} U+{codepoint:04X} bbox={got}，应为 {expected}")
        if actual[4] != 500:
            errors.append(f"{label} U+{codepoint:04X} 步进 {actual[4]}，应为 500")

    expect(0x2500, (x0, cy - light / 2, x1, cy + light / 2), "浅横线")
    expect(0x2502, (cx - light / 2, y0, cx + light / 2, y1), "浅竖线")
    expect(0x2501, (x0, cy - heavy / 2, x1, cy + heavy / 2), "粗横线")
    expect(0x2503, (cx - heavy / 2, y0, cx + heavy / 2, y1), "粗竖线")
    expect(0x2550, (x0, cy - gap / 2 - light, x1, cy + gap / 2 + light), "双横线")
    expect(0x2551, (cx - gap / 2 - light, y0, cx + gap / 2 + light, y1), "双竖线")
    expect(0x256D, (cx - light / 2, y0, x1, cy + light / 2), "圆弧 ╭")
    expect(0x256E, (x0, y0, cx + light / 2, cy + light / 2), "圆弧 ╮")
    expect(0x256F, (x0, cy - light / 2, cx + light / 2, y1), "圆弧 ╯")
    expect(0x2570, (cx - light / 2, cy - light / 2, x1, y1), "圆弧 ╰")
    for codepoint in (0x2571, 0x2572, 0x2573):
        expect(codepoint, (x0, y0, x1, y1), "对角线")

    missing: list[int] = []
    for codepoint in range(0x2500, 0x2580):
        name = cmap.get(codepoint)
        if not name:
            missing.append(codepoint)
            continue
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            missing.append(codepoint)
            continue
        if hmtx[name][0] != 500:
            errors.append(f"框线 U+{codepoint:04X} 步进 {hmtx[name][0]}，应为 500")
        if glyph.xMin < x0 or glyph.xMax > x1 or glyph.yMin < y0 or glyph.yMax > y1:
            errors.append(
                f"框线 U+{codepoint:04X} 越出单元格：({glyph.xMin},{glyph.yMin},{glyph.xMax},{glyph.yMax})"
            )
        if len(errors) >= MAX_REPORTED_WIDTH_ERRORS:
            break
    if missing:
        errors.append("缺少框线字形：" + " ".join(f"U+{cp:04X}" for cp in missing[:10]))
    return errors


def check_punctuation_alignment(font: TTFont) -> list[str]:
    """引号高低对齐、括号垂直居中一致、数字高度分层统一。"""
    errors: list[str] = []
    glyf = font["glyf"]
    cmap = font.getBestCmap() or {}

    def bounds(char: str):
        name = cmap.get(ord(char))
        if not name:
            return None
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            return None
        return glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax

    quotes = "\"'\u2018\u2019\u201c\u201d"
    for char in quotes:
        box = bounds(char)
        if box is None:
            errors.append(f"缺少引号 {char!r}")
        elif (box[1], box[3]) != (434, 793):
            errors.append(f"引号 {char!r} 垂直范围 y={box[1]}..{box[3]}，应统一为 434..793")

    centers: dict[str, float] = {}
    for char in "()[]{}":
        box = bounds(char)
        if box is None:
            errors.append(f"缺少括号 {char!r}")
            continue
        centers[char] = (box[1] + box[3]) / 2
    if centers and (max(centers.values()) - min(centers.values()) > 0.5):
        errors.append(f"括号垂直中心不统一：{centers}")
    for left, right in (("(", ")"), ("[", "]"), ("{", "}")):
        a, b = bounds(left), bounds(right)
        if a and b and (a[1], a[3]) != (b[1], b[3]):
            errors.append(f"括号对 {left}{right} 垂直范围不一致：{a[1]}..{a[3]} vs {b[1]}..{b[3]}")

    for digit in "0123456789":
        box = bounds(digit)
        if box is None:
            errors.append(f"缺少数字 {digit}")
            continue
        name = cmap[ord(digit)]
        if font["hmtx"][name][0] != 500:
            errors.append(f"数字 {digit} 步进 {font['hmtx'][name][0]}，应为 500")
        if box[1] not in (-8, 0) or box[3] not in (735, 743):
            errors.append(f"数字 {digit} 高度层不一致：y={box[1]}..{box[3]}（应为 -8/0..735/743）")
    six, nine = bounds("6"), bounds("9")
    if six and nine and (six[0], six[2]) != (nine[0], nine[2]):
        errors.append(f"数字 6/9 水平范围不对称：6={six[0]}..{six[2]}，9={nine[0]}..{nine[2]}")
    return errors


def glyph_signature(font: TTFont, glyph_name: str):
    glyph_set = font.getGlyphSet()
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[glyph_name].draw(recording)
    points = []
    for operator, args in recording.value:
        if operator in ("moveTo", "lineTo"):
            points.append((operator, (round(args[0][0], 1), round(args[0][1], 1))))
        elif operator in ("qCurveTo", "curveTo"):
            flat = []
            for point in args:
                flat.append(None if point is None else (round(point[0], 1), round(point[1], 1)))
            points.append((operator, tuple(flat)))
        else:
            points.append((operator, ()))
    return tuple(points)


def check_confusables(font: TTFont) -> list[str]:
    """易混字符必须有不同轮廓：0/O、1/I/l/i、点/句号。"""
    errors: list[str] = []
    cmap = font.getBestCmap() or {}
    groups = [("0", "O"), ("1", "I", "l", "i"), (".", "。")]
    for group in groups:
        signatures = {}
        for char in group:
            name = cmap.get(ord(char))
            if not name:
                errors.append(f"缺少易混检查字符 {char!r}")
                continue
            signature = glyph_signature(font, name)
            signatures.setdefault(signature, []).append(char)
        for chars in signatures.values():
            if len(chars) > 1:
                errors.append(f"易混字符轮廓相同：{' / '.join(chars)}")
    return errors


def check_hinting(font: TTFont) -> list[str]:
    """ttfautohint 后必须存在提示表，且汉字/ASCII/框线提示覆盖充分。"""
    errors: list[str] = []
    missing_tables = [tag for tag in ("fpgm", "prep", "cvt ", "gasp") if tag not in font]
    if missing_tables:
        return [f"缺少 TrueType hinting 表：{missing_tables}"]

    glyf = font["glyf"]
    cmap = font.getBestCmap() or {}

    def bytecode(name: str) -> bytes:
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            return b""
        program = getattr(glyph, "program", None)
        if program is None:
            return b""
        if hasattr(program, "getBytecode"):
            return program.getBytecode()
        return getattr(program, "bytecode", b"")

    counts = {"cjk": [0, 0], "ascii": [0, 0], "box": [0, 0]}
    for codepoint, name in cmap.items():
        kind = None
        if in_ranges(codepoint, CJK_RANGES):
            kind = "cjk"
        elif 0x21 <= codepoint <= 0x7E:
            kind = "ascii"
        elif 0x2500 <= codepoint <= 0x257F:
            kind = "box"
        if kind is None:
            continue
        code = bytecode(name)
        if not code:
            # 只有空字形可以没有指令；非空字形计入 hint 覆盖分母
            if glyf[name].numberOfContours == 0:
                continue
        counts[kind][0] += 1
        if code:
            counts[kind][1] += 1

    cjk, ascii_count, box = counts["cjk"], counts["ascii"], counts["box"]
    if cjk[0] and cjk[1] / cjk[0] < 0.97:
        errors.append(f"汉字 hinting 覆盖率过低：{cjk[1]}/{cjk[0]}")
    if ascii_count[0] and ascii_count[1] / ascii_count[0] < 0.95:
        errors.append(f"ASCII hinting 覆盖率过低：{ascii_count[1]}/{ascii_count[0]}")
    if box[0] and box[1] < box[0]:
        errors.append(f"框线 hinting 未全覆盖：{box[1]}/{box[0]}")
    print(
        f"  Hinting：CJK {cjk[1]}/{cjk[0]}，ASCII {ascii_count[1]}/{ascii_count[0]}，"
        f"框线 {box[1]}/{box[0]}"
    )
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


def check_metadata(font: TTFont) -> list[str]:
    """等宽标志与中文代码页声明：终端与老式 GDI 应用依赖这些字段。"""
    errors: list[str] = []
    fixed = font["post"].isFixedPitch
    if fixed != 1:
        errors.append(f"post.isFixedPitch = {fixed}，等宽字体应为 1")
    os2 = font["OS/2"]
    for bit, label in ((18, "936 简体中文"), (20, "950 繁体中文")):
        if not os2.ulCodePageRange1 & (1 << bit):
            errors.append(f"OS/2 ulCodePageRange1 未声明 {label}代码页")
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

    style = font["name"].getDebugName(2) or "Regular"
    errors: list[str] = []
    if font["head"].unitsPerEm != metrics["unitsPerEm"]:
        errors.append(
            f"unitsPerEm = {font['head'].unitsPerEm}，应为 {metrics['unitsPerEm']}"
        )
    errors += check_widths(font, metrics)
    errors += check_box_drawing(font)
    errors += check_box_metrics(font, metrics, style)
    errors += check_glyph_bounds(font, metrics)
    errors += check_cjk_centering(font)
    errors += check_cjk_centers(font)
    errors += check_punctuation_alignment(font)
    errors += check_confusables(font)
    errors += check_hinting(font)
    errors += check_glyf_flags(font)
    errors += check_names(font, names)
    errors += check_metadata(font)

    if errors:
        print(f"\n发现 {len(errors)} 个问题：")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("\n通过：度量、命名与网格对齐检查均无问题。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
