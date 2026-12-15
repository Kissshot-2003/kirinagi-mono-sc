"""第一版「科技感」造型试验：把汉字中尖锐的圆弧转角切成平直斜角。

原理：遍历 TrueType 二次曲线段，计算控制点处的转角与弦长。
转角大、弦长短的曲线通常是圆角，用曲线上 t=0.25 / 0.75 两点连成
平直切角；平缓的长弧保持不变，以保留书写感。

用法：
    python build/stylize.py dist/cjk-subset.ttf -o dist/cjk-subset-cut.ttf
    python build/stylize.py dist/cjk-subset.ttf -o dist/cjk-subset-cut.ttf --threshold 55 --max-chord 140
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

Point = tuple[float, float]


def distance(p0: Point, p1: Point) -> float:
    return math.hypot(p1[0] - p0[0], p1[1] - p0[1])


def turn_angle(p0: Point, control: Point, p2: Point) -> float:
    """返回控制点两侧方向的夹角（度）。"""
    v1 = (control[0] - p0[0], control[1] - p0[1])
    v2 = (p2[0] - control[0], p2[1] - control[1])
    n1 = math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 == 0 or n2 == 0:
        return 0.0
    cosine = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def midpoint(p0: Point, p1: Point) -> Point:
    return ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)


def quad_point(p0: Point, control: Point, p2: Point, t: float) -> Point:
    """二次贝塞尔曲线在参数 t 处的点。"""
    u = 1 - t
    return (
        u * u * p0[0] + 2 * t * u * control[0] + t * t * p2[0],
        u * u * p0[1] + 2 * t * u * control[1] + t * t * p2[1],
    )


def quad_segments(start: Point, points: list[Point]) -> list[tuple[Point, Point, Point]]:
    """把 qCurveTo 的参数拆成 (起点, 控制点, 终点) 的二次曲线段。"""
    controls = list(points[:-1])
    end = points[-1]
    segments = []
    current = start
    for index, control in enumerate(controls):
        if index + 1 < len(controls):
            segment_end = midpoint(control, controls[index + 1])
        else:
            segment_end = end
        segments.append((current, control, segment_end))
        current = segment_end
    return segments


def stylize_glyph(
    glyph_name: str,
    glyph_set,
    threshold: float,
    max_chord: float,
    cut: float,
) -> "object":
    recording = RecordingPen()
    glyph_set[glyph_name].draw(recording)

    pen = TTGlyphPen(None)
    current: Point | None = None
    contour_start: Point | None = None
    cuts = 0

    for operator, args in recording.value:
        if operator == "moveTo":
            current = contour_start = args[0]
            pen.moveTo(current)
        elif operator == "lineTo":
            current = args[0]
            pen.lineTo(current)
        elif operator == "qCurveTo":
            points = list(args)
            if points[-1] is None:
                points[-1] = contour_start
            for p0, control, p2 in quad_segments(current, points):
                chord = distance(p0, p2)
                if turn_angle(p0, control, p2) >= threshold and chord <= max_chord:
                    pen.lineTo(quad_point(p0, control, p2, cut))
                    pen.lineTo(quad_point(p0, control, p2, 1 - cut))
                    pen.lineTo(p2)
                    cuts += 1
                else:
                    pen.qCurveTo(control, p2)
            current = points[-1]
        elif operator == "closePath":
            pen.closePath()
        elif operator == "curveTo":
            # 输入应为 TrueType 二次轮廓；遇到三次曲线时原样保留
            pen.curveTo(*args)
            current = args[-1]
        else:
            raise ValueError(f"不支持的操作：{operator}")

    return pen.glyph(), cuts


def main() -> None:
    parser = argparse.ArgumentParser(description="把汉字圆角切成平直斜角")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", required=True, type=Path, help="输出 TTF")
    parser.add_argument("--threshold", type=float, default=50, help="切角的最小转角（度），默认 50")
    parser.add_argument("--max-chord", type=float, default=160, help="切角的最大弦长，默认 160")
    parser.add_argument("--cut", type=float, default=0.25, help="切角位置，默认 0.25")
    args = parser.parse_args()

    font = TTFont(args.font)
    glyph_set = font.getGlyphSet()
    glyf = font["glyf"]

    results = {}
    total_cuts = 0
    processed = 0
    for name in font.getGlyphOrder():
        if name == ".notdef":
            continue
        glyph = glyf[name]
        if glyph.numberOfContours == 0:
            continue
        new_glyph, cuts = stylize_glyph(
            name, glyph_set, args.threshold, args.max_chord, args.cut
        )
        new_glyph.recalcBounds(glyf)
        results[name] = new_glyph
        total_cuts += cuts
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
        f"已处理 {processed} 个字形，切角 {total_cuts} 处 → {args.output}"
        f"（threshold={args.threshold}, max-chord={args.max_chord}, cut={args.cut}）"
    )


if __name__ == "__main__":
    main()
