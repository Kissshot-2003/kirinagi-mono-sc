"""高频偏旁骨架改造试验：对 10 个左偏旁的轮廓做切角方化处理。

用法：
    python build/radical_trial.py
"""
from __future__ import annotations

import math
from pathlib import Path

from fontTools.ttLib import TTFont

from common import DIST_DIR

# 10 个左偏旁 × 10 个常用字
GROUPS = {
    "氵": "没法活河海洋洗清游演",
    "讠": "话说认识语读课请谁谢",
    "扌": "打找把拉接推提换报指",
    "亻": "他们你作住做体位但使",
    "忄": "快情怕慢懂忙怪性怀悔",
    "纟": "给结线组经细织续练级",
    "钅": "铁银错钱针钟销锁铺镇",
    "木": "树林机权材村校样根桥",
    "口": "吃叫听咱吧呢啊唱喝味",
    "日": "时明晚昨晴暗晒映旺昭",
}
RADICAL_CHARS = "".join(GROUPS.values())

# 判定左偏旁轮廓的右边界：只处理 xMax 不超过该值的独立轮廓
RADICAL_X_LIMIT = 465
TURN_THRESHOLD = 32.0
CUT_MAX = 46.0
CUT_RATIO = 0.30


def turn_angle(prev, cur, nxt) -> float:
    v1 = (cur[0] - prev[0], cur[1] - prev[1])
    v2 = (nxt[0] - cur[0], nxt[1] - cur[1])
    l1 = math.hypot(*v1)
    l2 = math.hypot(*v2)
    if l1 < 1e-6 or l2 < 1e-6:
        return 0.0
    cos = (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos))))


def chamfer(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    n = len(points)
    out: list[tuple[float, float]] = []
    for i in range(n):
        prev, cur, nxt = points[(i - 1) % n], points[i], points[(i + 1) % n]
        v1 = (cur[0] - prev[0], cur[1] - prev[1])
        v2 = (nxt[0] - cur[0], nxt[1] - cur[1])
        l1 = math.hypot(*v1)
        l2 = math.hypot(*v2)
        angle = turn_angle(prev, cur, nxt)
        if l1 < 1e-6 or l2 < 1e-6 or angle < TURN_THRESHOLD:
            out.append(cur)
            continue
        amount = min(CUT_MAX, l1 * CUT_RATIO, l2 * CUT_RATIO)
        if amount < 2:
            out.append(cur)
            continue
        a = (cur[0] - v1[0] / l1 * amount, cur[1] - v1[1] / l1 * amount)
        b = (cur[0] + v2[0] / l2 * amount, cur[1] + v2[1] / l2 * amount)
        out.extend((a, b))
    return out


def split_contours(glyph):
    coords, end_pts, flags = glyph.getCoordinates(glyf)
    contours = []
    start = 0
    for end in end_pts:
        pts = [(coords[i][0], coords[i][1]) for i in range(start, end + 1)]
        flg = [flags[i] for i in range(start, end + 1)]
        contours.append((pts, flg))
        start = end + 1
    return coords, end_pts, flags, contours


def main() -> None:
    from fontTools import subset
    from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
    from fontTools.ttLib.tables.ttProgram import Program

    base = DIST_DIR / "radical-base.ttf"
    source = DIST_DIR / "cjk-regular-styled.ttf"
    if not source.exists():
        raise SystemExit(f"缺少 {source}，请先运行完整构建")

    # 用试验字符集从当前汉字字体生成基线与试验子集
    base_font = TTFont(source)
    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.notdef_outline = True
    options.recalc_bounds = True
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(text=RADICAL_CHARS)
    subsetter.subset(base_font)
    base_font.save(base)

    global glyf
    font = TTFont(base)
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    cmap = font.getBestCmap()
    touched_glyphs = 0
    touched_contours = 0

    for char in RADICAL_CHARS:
        name = cmap.get(ord(char))
        if not name:
            print("缺字:", char)
            continue
        glyph = glyf[name]
        if glyph.numberOfContours <= 0:
            continue
        coords, end_pts, flags, contours = split_contours(glyph)
        new_coords: list[tuple[float, float]] = []
        new_flags: list[int] = []
        new_ends: list[int] = []
        changed = False
        for pts, flg in contours:
            xs = [p[0] for p in pts]
            if max(xs) <= RADICAL_X_LIMIT and len(pts) >= 3:
                new_pts = chamfer(pts)
                new_coords.extend(new_pts)
                new_flags.extend([1] * len(new_pts))
                changed = True
                touched_contours += 1
            else:
                new_coords.extend(pts)
                new_flags.extend(flg)
            new_ends.append(len(new_coords) - 1)
        if not changed:
            continue
        glyph = Glyph()
        glyph.numberOfContours = len(contours)
        glyph.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y in new_coords])
        glyph.flags = bytearray(new_flags)
        glyph.endPtsOfContours = new_ends
        glyph.program = Program()
        glyph.recalcBounds(glyf)
        glyf[name] = glyph
        advance, _ = hmtx[name]
        hmtx[name] = (advance, glyph.xMin)
        touched_glyphs += 1

    if hasattr(font["maxp"], "recalc"):
        font["maxp"].recalc(font)
    if hasattr(font["head"], "recalc"):
        font["head"].recalc(font)

    output = DIST_DIR / "radical-trial.ttf"
    font.save(output)
    print(f"处理字形 {touched_glyphs} 个，切角轮廓 {touched_contours} 个 → {output}")


if __name__ == "__main__":
    main()
