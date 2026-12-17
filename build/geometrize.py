"""把曲线几何化为折线（可选网格吸附），探索更硬朗的科技感。

原理：对每段二次曲线按最大偏差 tolerance 计算需要的折线段数，
整条轮廓先收集成折线，再统一做网格吸附，避免相邻段接点错位。

用法：
    python build/geometrize.py dist/cjk-subset-scaled.ttf -o dist/cjk-geo8.ttf --tolerance 8
    python build/geometrize.py dist/cjk-subset-scaled.ttf -o dist/cjk-geo16-snap10.ttf --tolerance 16 --snap 10
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

Point = tuple[float, float]


def midpoint(p0: Point, p1: Point) -> Point:
    return ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)


def quad_point(p0: Point, control: Point, p2: Point, t: float) -> Point:
    u = 1 - t
    return (
        u * u * p0[0] + 2 * t * u * control[0] + t * t * p2[0],
        u * u * p0[1] + 2 * t * u * control[1] + t * t * p2[1],
    )


def quad_segments(start: Point, points: list[Point]) -> list[tuple[Point, Point, Point]]:
    controls = list(points[:-1])
    end = points[-1]
    segments = []
    current = start
    for index, control in enumerate(controls):
        segment_end = midpoint(control, controls[index + 1]) if index + 1 < len(controls) else end
        segments.append((current, control, segment_end))
        current = segment_end
    return segments


def flatten_quad(p0: Point, control: Point, p2: Point, tolerance: float) -> list[Point]:
    """按最大偏差 tolerance 把二次曲线拆成折线点（不含起点）。"""
    deviation = math.dist(control, midpoint(p0, p2)) / 2
    if deviation <= tolerance:
        return [p2]
    count = max(2, math.ceil(math.sqrt(deviation / tolerance)))
    return [quad_point(p0, control, p2, index / count) for index in range(1, count + 1)]


def recording_contours(recording, tolerance: float):
    """把录制结果拆成折线轮廓。"""
    contour: list[Point] = []
    for operator, args in recording.value:
        if operator == "moveTo":
            if contour:
                yield contour
            contour = [args[0]]
        elif operator == "lineTo":
            contour.append(args[0])
        elif operator == "qCurveTo":
            points = list(args)
            if not contour:
                # 全离线点轮廓：TrueType 以首尾两个离线点的中点为隐含起点
                off_curve = [point for point in points if point is not None]
                contour = [midpoint(off_curve[-1], off_curve[0])]
            if points[-1] is None:
                points[-1] = contour[0]
            for p0, control, p2 in quad_segments(contour[-1], points):
                contour.extend(flatten_quad(p0, control, p2, tolerance))
        elif operator == "closePath":
            if contour:
                yield contour
            contour = []
        elif operator == "curveTo":
            raise ValueError("暂不支持三次曲线，请先转换为 TrueType 轮廓。")
        elif operator == "endPath":
            if contour:
                yield contour
            contour = []
    if contour:
        yield contour


def snap(point: Point, grid: float) -> Point:
    if grid <= 0:
        return point
    return (round(point[0] / grid) * grid, round(point[1] / grid) * grid)


def regularize(points: list[Point], tolerance: float) -> list[Point]:
    """把接近水平/垂直的线段拉正，包括闭合段。"""
    if len(points) < 3:
        return points
    result = [points[0]]
    for point in points[1:]:
        prev = result[-1]
        dx, dy = point[0] - prev[0], point[1] - prev[1]
        if abs(dy) <= tolerance and abs(dx) > tolerance:
            point = (point[0], prev[1])
        elif abs(dx) <= tolerance and abs(dy) > tolerance:
            point = (prev[0], point[1])
        result.append(point)

    first, last = result[0], result[-1]
    dx, dy = first[0] - last[0], first[1] - last[1]
    if abs(dy) <= tolerance and abs(dx) > tolerance:
        result[-1] = (last[0], first[1])
    elif abs(dx) <= tolerance and abs(dy) > tolerance:
        result[-1] = (first[0], last[1])
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="曲线折线化与网格吸附")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", required=True, type=Path, help="输出 TTF")
    parser.add_argument("--tolerance", type=float, default=12, help="折线最大偏差，默认 12")
    parser.add_argument("--snap", type=float, default=0, help="坐标吸附网格，0 表示不吸附")
    parser.add_argument("--orthogonal", action="store_true", help="把接近水平/垂直的线段拉正")
    parser.add_argument("--orthogonal-tolerance", type=float, default=8, help="方向吸附容差，默认 8")
    args = parser.parse_args()

    font = TTFont(args.font)
    glyph_set = font.getGlyphSet()
    glyf = font["glyf"]

    results = {}
    processed = 0
    for name in font.getGlyphOrder():
        if name == ".notdef":
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        recording = RecordingPen()
        glyph_set[name].draw(recording)

        pen = TTGlyphPen(None)
        for contour in recording_contours(recording, args.tolerance):
            points = [snap(point, args.snap) for point in contour]
            if args.orthogonal:
                points = regularize(points, args.orthogonal_tolerance)
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()

        new_glyph = pen.glyph()
        new_glyph.recalcBounds(glyf)
        results[name] = new_glyph
        processed += 1

    for name, glyph in results.items():
        glyf[name] = glyph

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    font.save(args.output)
    print(
        f"已处理 {processed} 个字形 → {args.output}"
        f"（tolerance={args.tolerance}, snap={args.snap}）"
    )


if __name__ == "__main__":
    main()
