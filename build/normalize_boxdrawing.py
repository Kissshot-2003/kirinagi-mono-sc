"""重建框线与制表符（U+2500–U+257F），统一笔画粗细并锁定到 500×1250 行框。

处理策略：
- 直线、转角、T 形、十字、双线与虚线：保留 Iosevka 原有拓扑，把坐标从旧笔画边界
  分段映射到统一规范（浅线 T、粗线 H、双线间隙 G），保证任意拼接无断缝、无线宽跳变；
- 四角圆弧 U+256D–2570：按半径 250 的四分之一圆环重新生成，线宽 = T；
- 对角线 U+2571–2573：按 45° 方向/线宽 T 生成并裁剪到单元格内，不再溢出网格。

规范存放在 config/metrics.json 的 "box" 字段：
    lightThickness / heavyThickness 按子家族名取不同值，doubleGap 统一。

用法：
    python build/normalize_boxdrawing.py dist/KirinagiMonoSC-Regular.ttf --style Regular
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import pathops
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from common import load_metrics

CENTER_X = 250
CENTER_Y = 375
CELL_X_MIN, CELL_X_MAX = 0, 500
CELL_Y_MIN, CELL_Y_MAX = -250, 1000

# Iosevka 34.9.2 三个字重的框线设计坐标不同（对齐行框后测量）
OLD_COORDS = {
    "Regular": {
        "light_x": (215, 285),
        "heavy_x": (181, 319),
        "double_x": (153, 222, 278, 347),
        "light_y": (344, 406),
        "heavy_y": (313, 437),
        "double_y": (281, 344, 406, 469),
    },
    "Medium": {
        "light_x": (211, 289),
        "heavy_x": (172, 328),
        "double_x": (142, 220, 280, 358),
        "light_y": (341, 409),
        "heavy_y": (306, 444),
        "double_y": (272, 341, 409, 478),
    },
    "Bold": {
        "light_x": (205, 295),
        "heavy_x": (160, 340),
        "double_x": (128, 218, 282, 372),
        "light_y": (336, 414),
        "heavy_y": (298, 452),
        "double_y": (259, 336, 414, 491),
    },
}

ARC_CODEPOINTS = {0x256D: (-1, 1), 0x256E: (-1, -1), 0x256F: (1, -1), 0x2570: (1, 1)}
# sv: 竖臂方向（+1 向上、-1 向下）；sh: 横臂方向（+1 向右、-1 向左）
DIAGONAL_CODEPOINTS = (0x2571, 0x2572, 0x2573)


def drawer_from_recording(recording, pen):
    for operator, args in recording.value:
        if operator == "moveTo":
            pen.moveTo(args[0])
        elif operator == "lineTo":
            pen.lineTo(args[0])
        elif operator == "qCurveTo":
            pen.qCurveTo(*args)
        elif operator == "closePath":
            pen.closePath()
        elif operator == "endPath":
            pen.endPath()
        elif operator == "curveTo":
            raise ValueError("不支持三次曲线，请先转换为 TrueType 二次曲线")
        else:
            raise ValueError(f"未知绘制指令：{operator}")


def remap_coordinate(value: float, mapping: dict[float, float]) -> float:
    return mapping.get(round(value, 3), value)


def build_remaps(old: dict, double_x: bool, double_y: bool, light: float, heavy: float, gap: float):
    light_x, heavy_x, double_x_old = old["light_x"], old["heavy_x"], old["double_x"]
    light_y, heavy_y, double_y_old = old["light_y"], old["heavy_y"], old["double_y"]
    x_map = {
        light_x[0]: CENTER_X - light / 2,
        light_x[1]: CENTER_X + light / 2,
        heavy_x[0]: CENTER_X - heavy / 2,
        heavy_x[1]: CENTER_X + heavy / 2,
    }
    if double_x:
        x_map.update(
            {
                double_x_old[0]: CENTER_X - gap / 2 - light,
                double_x_old[1]: CENTER_X - gap / 2,
                double_x_old[2]: CENTER_X + gap / 2,
                double_x_old[3]: CENTER_X + gap / 2 + light,
            }
        )
    y_map = {
        light_y[0]: CENTER_Y - light / 2,
        light_y[1]: CENTER_Y + light / 2,
        heavy_y[0]: CENTER_Y - heavy / 2,
        heavy_y[1]: CENTER_Y + heavy / 2,
    }
    if double_y:
        y_map.update(
            {
                double_y_old[0]: CENTER_Y - gap / 2 - light,
                double_y_old[1]: CENTER_Y - gap / 2,
                double_y_old[2]: CENTER_Y + gap / 2,
                double_y_old[3]: CENTER_Y + gap / 2 + light,
            }
        )
    return x_map, y_map


def remap_glyph(glyph_set, glyph_name, old: dict, light: float, heavy: float, gap: float):
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[glyph_name].draw(recording)
    coordinates = []
    for operator, args in recording.value:
        if operator in ("moveTo", "lineTo"):
            coordinates.append(round(args[0][0], 3))
            coordinates.append(round(args[0][1], 3))
        elif operator in ("qCurveTo", "curveTo"):
            raise ValueError(f"{glyph_name} 含曲线，不能按矩形边界映射")
    xs = {value for value in coordinates[::2]}
    ys = {value for value in coordinates[1::2]}
    double_x = bool(xs & set(old["double_x"]))
    # 细线边界与双线内侧边界可能重合，需用双线独有的外边界判断
    double_y = bool(ys & {old["double_y"][0], old["double_y"][3]})
    x_map, y_map = build_remaps(old, double_x, double_y, light, heavy, gap)

    pen = TTGlyphPen(None)
    for operator, args in recording.value:
        if operator == "moveTo":
            point = args[0]
            pen.moveTo((remap_coordinate(point[0], x_map), remap_coordinate(point[1], y_map)))
        elif operator == "lineTo":
            point = args[0]
            pen.lineTo((remap_coordinate(point[0], x_map), remap_coordinate(point[1], y_map)))
        elif operator == "closePath":
            pen.closePath()
        elif operator == "endPath":
            pen.endPath()
        else:
            raise ValueError(f"{glyph_name} 含不支持的绘制指令：{operator}")
    return pen.glyph()


def polygon_from_arc(sv: int, sh: int, light: float, radius: float = 250.0, steps: int = 16):
    """生成四角圆弧的单圈轮廓多边形（外弧 + 内弧 + 两条端边）。"""
    arc_cx = CENTER_X + sh * radius
    arc_cy = CENTER_Y + sv * radius
    half = light / 2
    outer_r = radius + half
    inner_r = radius - half
    start_angle = math.radians(180 if sh > 0 else 0)
    end_angle = math.radians(-90 if sv > 0 else 90)
    delta = (end_angle - start_angle + math.pi) % (2 * math.pi) - math.pi
    points = []
    # 外侧竖臂：从单元格边界到外弧起点
    vertical_x_outer = CENTER_X - sh * half
    vertical_x_inner = CENTER_X + sh * half
    boundary_y = CELL_Y_MAX if sv > 0 else CELL_Y_MIN
    points.append((vertical_x_outer, boundary_y))
    for index in range(steps + 1):
        angle = start_angle + delta * index / steps
        points.append((arc_cx + outer_r * math.cos(angle), arc_cy + outer_r * math.sin(angle)))
    # 外弧终点在横臂边界，接内侧横臂端点
    for index in range(steps, -1, -1):
        angle = start_angle + delta * index / steps
        points.append((arc_cx + inner_r * math.cos(angle), arc_cy + inner_r * math.sin(angle)))
    points.append((vertical_x_inner, boundary_y))

    # 去掉连续重复点
    cleaned = []
    for point in points:
        rounded = (round(point[0]), round(point[1]))
        if not cleaned or cleaned[-1] != rounded:
            cleaned.append(rounded)
    if cleaned[0] == cleaned[-1]:
        cleaned.pop()
    return cleaned


def clip_polygon(points, x_min, y_min, x_max, y_max):
    """Sutherland–Hodgman 多边形裁剪到轴对齐矩形。"""
    def clip_edge(poly, inside, intersect):
        result = []
        if not poly:
            return result
        previous = poly[-1]
        prev_inside = inside(previous)
        for current in poly:
            cur_inside = inside(current)
            if cur_inside:
                if not prev_inside:
                    result.append(intersect(previous, current))
                result.append(current)
            elif prev_inside:
                result.append(intersect(previous, current))
            previous = current
            prev_inside = cur_inside
        return result

    def vertical_intersection(x_edge):
        def fn(p1, p2):
            t = (x_edge - p1[0]) / (p2[0] - p1[0])
            return (x_edge, p1[1] + t * (p2[1] - p1[1]))
        return fn

    def horizontal_intersection(y_edge):
        def fn(p1, p2):
            t = (y_edge - p1[1]) / (p2[1] - p1[1])
            return (p1[0] + t * (p2[0] - p1[0]), y_edge)
        return fn

    poly = list(points)
    poly = clip_edge(poly, lambda p: p[0] >= x_min, vertical_intersection(x_min))
    poly = clip_edge(poly, lambda p: p[0] <= x_max, vertical_intersection(x_max))
    poly = clip_edge(poly, lambda p: p[1] >= y_min, horizontal_intersection(y_min))
    poly = clip_edge(poly, lambda p: p[1] <= y_max, horizontal_intersection(y_max))
    return poly


def diagonal_polygon(start, end, light: float):
    x0, y0 = start
    x1, y1 = end
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    half = light / 2
    corners = [
        (x0 + nx * half, y0 + ny * half),
        (x1 + nx * half, y1 + ny * half),
        (x1 - nx * half, y1 - ny * half),
        (x0 - nx * half, y0 - ny * half),
    ]
    clipped = clip_polygon(corners, CELL_X_MIN, CELL_Y_MIN, CELL_X_MAX, CELL_Y_MAX)
    return [(round(x), round(y)) for x, y in clipped]


def draw_polygons(polygons, union: bool = False):
    paths = []
    for polygon in polygons:
        path = pathops.Path()
        path.moveTo(*polygon[0])
        for point in polygon[1:]:
            path.lineTo(*point)
        path.close()
        paths.append(path)
    if union and len(paths) > 1:
        combined = paths[0]
        for path in paths[1:]:
            combined = pathops.op(combined, path, pathops.PathOp.UNION)
        paths = [combined]
    pen = TTGlyphPen(None)
    for path in paths:
        path.draw(pen)
    return pen.glyph()


def update_glyph(font: TTFont, glyph_set, name: str, new_glyph) -> None:
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    new_glyph.recalcBounds(glyf)
    glyf[name] = new_glyph
    advance = hmtx[name][0]
    hmtx[name] = (advance, new_glyph.xMin)


def main() -> None:
    parser = argparse.ArgumentParser(description="重建框线与制表符，统一线宽并锁定行框")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    parser.add_argument(
        "--style",
        choices=["Regular", "Medium", "Bold"],
        default="Regular",
        help="子家族名，用于选择线宽档位",
    )
    args = parser.parse_args()

    metrics = load_metrics()
    box = metrics["box"]
    light = float(box["lightThickness"][args.style])
    heavy = float(box["heavyThickness"][args.style])
    gap = float(box["doubleGap"])
    radius = float(box.get("arcRadius", 250))
    old = OLD_COORDS[args.style]

    font = TTFont(args.font)
    cmap = font.getBestCmap() or {}
    glyf = font["glyf"]
    glyph_set = font.getGlyphSet()

    rebuilt = 0
    # 1) 直线 / 转角 / T 形 / 十字 / 双线 / 虚线 / 半线：坐标分段映射
    remap_codepoints = (
        list(range(0x2500, 0x256D)) + list(range(0x2574, 0x2580))
    )
    for codepoint in remap_codepoints:
        name = cmap.get(codepoint)
        if not name:
            raise SystemExit(f"字体缺少框线字符 U+{codepoint:04X}")
        new_glyph = remap_glyph(glyph_set, name, old, light, heavy, gap)
        update_glyph(font, glyph_set, name, new_glyph)
        rebuilt += 1

    # 2) 四角圆弧
    for codepoint, (sv, sh) in ARC_CODEPOINTS.items():
        name = cmap.get(codepoint)
        if not name:
            raise SystemExit(f"字体缺少圆弧字符 U+{codepoint:04X}")
        polygon = polygon_from_arc(sv, sh, light, radius)
        new_glyph = draw_polygons([polygon])
        update_glyph(font, glyph_set, name, new_glyph)
        rebuilt += 1

    # 3) 对角线（裁剪到单元格）
    slash = diagonal_polygon((CELL_X_MIN, CELL_Y_MIN), (CELL_X_MAX, CELL_Y_MAX), light)
    backslash = diagonal_polygon((CELL_X_MIN, CELL_Y_MAX), (CELL_X_MAX, CELL_Y_MIN), light)
    for codepoint, polygons in (
        (0x2571, [slash]),
        (0x2572, [backslash]),
        (0x2573, [slash, backslash]),
    ):
        name = cmap.get(codepoint)
        if not name:
            raise SystemExit(f"字体缺少对角线字符 U+{codepoint:04X}")
        new_glyph = draw_polygons(polygons, union=(codepoint == 0x2573))
        update_glyph(font, glyph_set, name, new_glyph)
        rebuilt += 1

    if rebuilt != 128:
        raise SystemExit(f"框线字符重建数量异常：{rebuilt}，应为 128")

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)
    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(
        f"已重建 {rebuilt} 个框线字形（{args.style}：light={light:g}, heavy={heavy:g}, "
        f"gap={gap:g}, arcRadius={radius:g}）→ {output}"
    )


if __name__ == "__main__":
    main()
