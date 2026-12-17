"""校准汉字墨迹中心到 1000 单位网格中心，并修正越出墨迹格的字形。

做两件事（只改位置，不改步进）：
1. 计算 8105 个通用规范汉字包围盒中心的均值，将整组汉字平移到 (500, 375)；
2. 对越出 [0, 1000] × [-250, 1000] 墨迹格的字符（含全角标点）做最小位移拉回格内。

位移通过分解轮廓完成，并同步 hmtx 的 lsb = xMin，避免二次偏移。

用法：
    python build/center_cjk.py dist/cjk-regular-styled.ttf -o dist/cjk-regular-centered.ttf
"""
from __future__ import annotations

import argparse
import statistics
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

CJK_RANGES = [
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0x20000, 0x2FA1F),
]
CELL_X_MIN, CELL_X_MAX = 0, 1000
CELL_Y_MIN, CELL_Y_MAX = -250, 1000


def is_cjk(codepoint: int) -> bool:
    return any(start <= codepoint <= end for start, end in CJK_RANGES)


def glyph_bounds(glyf, glyph):
    """返回字形的 (xMin, yMin, xMax, yMax)，空字形返回 None。"""
    if glyph.numberOfContours == 0:
        return None
    return glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax


def transform_glyph(glyph_set, name, transform, glyf):
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[name].draw(recording)
    pen = TTGlyphPen(None)
    recording.replay(TransformPen(pen, transform))
    new_glyph = pen.glyph()
    new_glyph.recalcBounds(glyf)
    return new_glyph


def translate_glyph(glyph_set, name, dx: float, dy: float, glyf):
    return transform_glyph(glyph_set, name, Transform(1, 0, 0, 1, dx, dy), glyf)


def main() -> None:
    parser = argparse.ArgumentParser(description="校准汉字网格中心并修正溢出")
    parser.add_argument("font", type=Path, help="输入汉字子集 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    parser.add_argument("--target-x", type=float, default=500.0)
    parser.add_argument("--target-y", type=float, default=375.0)
    args = parser.parse_args()

    font = TTFont(args.font)
    cmap = font.getBestCmap() or {}
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    glyph_set = font.getGlyphSet()

    # 0) 个别全角符号（如 U+3031/3032 竖排假名重复号）墨迹超过整格，先等比缩进格内
    cell_width = CELL_X_MAX - CELL_X_MIN
    cell_height = CELL_Y_MAX - CELL_Y_MIN
    scaled_names: dict[str, float] = {}
    for codepoint, name in cmap.items():
        if name in scaled_names:
            continue
        bounds = glyph_bounds(glyf, glyf[name])
        if bounds is None:
            continue
        x_min, y_min, x_max, y_max = bounds
        width, height = x_max - x_min, y_max - y_min
        if width > cell_width or height > cell_height:
            factor = min(cell_width / width, cell_height / height) * 0.98
            center_x, center_y = (x_min + x_max) / 2, (y_min + y_max) / 2
            transform = Transform(
                factor,
                0,
                0,
                factor,
                (CELL_X_MIN + CELL_X_MAX) / 2 - center_x * factor,
                (CELL_Y_MIN + CELL_Y_MAX) / 2 - center_y * factor,
            )
            new_glyph = transform_glyph(glyph_set, name, transform, glyf)
            glyf[name] = new_glyph
            advance, _ = hmtx[name]
            hmtx[name] = (advance, new_glyph.xMin)
            scaled_names[name] = factor
    if scaled_names:
        print("已把超格字形等比缩入格内：" + ", ".join(f"{name}×{factor:.3f}" for name, factor in scaled_names.items()))

    centers_x: list[float] = []
    centers_y: list[float] = []
    for codepoint, name in cmap.items():
        if not is_cjk(codepoint):
            continue
        glyph = glyf[name]
        bounds = glyph_bounds(glyf, glyph)
        if bounds is None:
            continue
        x_min, y_min, x_max, y_max = bounds
        centers_x.append((x_min + x_max) / 2)
        centers_y.append((y_min + y_max) / 2)

    mean_x = statistics.mean(centers_x)
    mean_y = statistics.mean(centers_y)
    shift_x = round(args.target_x - mean_x)
    shift_y = round(args.target_y - mean_y)
    print(
        f"汉字中心均值：x={mean_x:.2f}, y={mean_y:.2f} → "
        f"整体平移 ({shift_x:+d}, {shift_y:+d})"
    )

    # 计算每个字符的最终位移：汉字先整体平移，再按需做溢出回拉
    shifts: dict[str, tuple[int, int]] = {}
    clamped = 0
    for codepoint in sorted(cmap):
        name = cmap[codepoint]
        if name in shifts:
            continue
        glyph = glyf[name]
        bounds = glyph_bounds(glyf, glyph)
        if bounds is None:
            continue
        x_min, y_min, x_max, y_max = bounds
        dx = shift_x if is_cjk(codepoint) else 0
        dy = shift_y if is_cjk(codepoint) else 0
        original_dx, original_dy = dx, dy
        if x_min + dx < CELL_X_MIN:
            dx += CELL_X_MIN - (x_min + dx)
        if x_max + dx > CELL_X_MAX:
            dx -= (x_max + dx) - CELL_X_MAX
        if y_min + dy < CELL_Y_MIN:
            dy += CELL_Y_MIN - (y_min + dy)
        if y_max + dy > CELL_Y_MAX:
            dy -= (y_max + dy) - CELL_Y_MAX
        if (dx, dy) != (original_dx, original_dy):
            clamped += 1
        if dx or dy:
            shifts[name] = (int(dx), int(dy))

    for name, (dx, dy) in shifts.items():
        new_glyph = translate_glyph(glyph_set, name, dx, dy, glyf)
        glyf[name] = new_glyph
        advance, _ = hmtx[name]
        hmtx[name] = (advance, new_glyph.xMin)

    # 复算最终均值
    new_x: list[float] = []
    new_y: list[float] = []
    overflow: list[str] = []
    for codepoint, name in cmap.items():
        glyph = glyf[name]
        bounds = glyph_bounds(glyf, glyph)
        if bounds is None:
            continue
        x_min, y_min, x_max, y_max = bounds
        if x_min < CELL_X_MIN or x_max > CELL_X_MAX or y_min < CELL_Y_MIN or y_max > CELL_Y_MAX:
            overflow.append(name)
        if is_cjk(codepoint):
            new_x.append((x_min + x_max) / 2)
            new_y.append((y_min + y_max) / 2)

    if overflow:
        raise SystemExit(f"仍有 {len(overflow)} 个字形越出墨迹格：{overflow[:10]}")

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(
        f"最终汉字中心均值：x={statistics.mean(new_x):.2f}, y={statistics.mean(new_y):.2f}；"
        f"移动 {len(shifts)} 个字形（溢出回拉 {clamped} 个）→ {output}"
    )


if __name__ == "__main__":
    main()
