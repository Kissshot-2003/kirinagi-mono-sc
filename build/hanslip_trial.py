"""汉简隶书方向笔形试验：以 Ma Shan Zheng 为笔形基底生成「雾栀等宽新隶」试验字体。

说明：
  * 这是风格验证用的试验字体，不进入正式构建、校验与发布包。
  * 只替换汉字与全角标点轮廓；拉丁、框线、度量与 name 表沿用雾栀等宽新黑。
  * 对 Ma Shan Zheng 轮廓做压扁（--scale-y）、垂直斜势（--shear）与居中，
    并逐字检查不超出 1000 单元格。
  * 基底字体 Ma Shan Zheng 采用 SIL OFL 1.1，详见 sources/hanslip/README.md 与 OFL.txt。

用法：
    python build/hanslip_trial.py
    python build/hanslip_trial.py --scale-x 1.02 --scale-y 0.74 --shear 0.065
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "dist" / "KirinagiMonoSC-Regular.ttf"
SOURCE = ROOT / "sources" / "hanslip" / "MaShanZheng-Regular.ttf"
DEFAULT_OUT = ROOT / "dist" / "trial" / "KirinagiXinli-Trial-Regular.ttf"
CHARSET = ROOT / "data" / "general-standard-8105.txt"

CJK_RANGES = [(0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0x20000, 0x2FA1F)]
WINDOWS_EN = (3, 1, 0x409)
WINDOWS_ZH = (3, 1, 0x804)


def in_cjk(cp: int) -> bool:
    return any(a <= cp <= b for a, b in CJK_RANGES)


def make_transform(sx: float, sy: float, shear: float, center_y: float, shrink: float = 1.0):
    """源字体视觉中心约 (500, 353)，目标单元格视觉中心 (500, center_y)。"""
    sx *= shrink
    sy *= shrink
    shear *= shrink
    dx = 500 - 500 * sx
    dy = center_y - sy * 353 - shear * 500
    return (sx, shear, 0.0, sy, dx, dy)


def draw_transformed(src_set, src_name: str, transform):
    rec = DecomposingRecordingPen(src_set)
    src_set[src_name].draw(rec)
    pen = TTGlyphPen(None)
    rec.replay(TransformPen(pen, transform))
    glyph = pen.glyph()
    glyph.recalcBounds(None)
    return glyph


def set_trial_names(font: TTFont) -> None:
    name = font["name"]
    for name_id in (1, 2, 3, 4, 5, 6, 8, 9, 10, 16, 17):
        name.removeNames(nameID=name_id)
    en = {
        1: "Wuzhi Xinli Trial",
        2: "Regular",
        3: "0.1.0-trial;KRNG;WuzhiXinliTrial-Regular",
        4: "Wuzhi Xinli Trial Regular",
        5: "Version 0.1.0-trial",
        6: "WuzhiXinliTrial-Regular",
        8: "Kirinagi (雾栀) Font Project",
        9: "Kirinagi (雾栀) Font Project",
        10: "Experimental Han-slip clerical style trial for Wuzhi Xinli (雾栀等宽新隶). Hanzi outlines derived from Ma Shan Zheng, flattened and sheared. Not a production release.",
        16: "Wuzhi Xinli Trial",
        17: "Regular",
    }
    for name_id, value in en.items():
        name.setName(value, name_id, *WINDOWS_EN)
    zh = {
        1: "雾栀等宽新隶（试验）",
        4: "雾栀等宽新隶（试验） 常规",
        16: "雾栀等宽新隶（试验）",
        17: "常规",
    }
    for name_id, value in zh.items():
        name.setName(value, name_id, *WINDOWS_ZH)
    name.setName(
        "Trial font for Wuzhi Xinli (雾栀等宽新隶), an experimental Han-slip clerical direction. "
        "Hanzi outlines derived from Ma Shan Zheng, Copyright 2018 The Ma Shan Zheng Project Authors "
        "(https://github.com/googlefonts/mashanzheng), modified by flattening and shearing. "
        "Latin glyphs from Iosevka, Copyright 2015-2026, Renzhi Li (aka. Belleve Invis, belleve@typeof.net). "
        "Licensed under the SIL Open Font License, Version 1.1.",
        0,
        *WINDOWS_EN,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="生成雾栀等宽新隶笔形试验字体")
    parser.add_argument("--scale-x", type=float, default=1.02)
    parser.add_argument("--scale-y", type=float, default=0.74)
    parser.add_argument("--shear", type=float, default=0.065)
    parser.add_argument("--center-y", type=float, default=376)
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    if not TARGET.exists():
        raise SystemExit(f"缺少正式字体：{TARGET}（请先运行 build/build.ps1）")
    if not SOURCE.exists():
        raise SystemExit(f"缺少试验基底字体：{SOURCE}（见 sources/hanslip/README.md）")

    target = TTFont(TARGET)
    source = TTFont(SOURCE)
    src_set = source.getGlyphSet()
    src_cmap = source.getBestCmap()
    tgt_cmap = target.getBestCmap()
    glyf = target["glyf"]
    hmtx = target["hmtx"]

    replaced = 0
    shrunk = 0
    missing = []
    for cp, gname in sorted(tgt_cmap.items()):
        is_cjk = in_cjk(cp)
        is_fullwidth = 0xFF01 <= cp <= 0xFF60
        if not (is_cjk or is_fullwidth):
            continue
        if cp not in src_cmap:
            if is_cjk:
                missing.append(cp)
            continue
        src_name = src_cmap[cp]
        shrink = 1.0
        for _ in range(6):
            tr = make_transform(args.scale_x, args.scale_y, args.shear, args.center_y, shrink)
            glyph = draw_transformed(src_set, src_name, tr)
            if glyph.numberOfContours == 0:
                break
            glyph.recalcBounds(None)
            if glyph.xMin >= 4 and glyph.xMax <= 996 and glyph.yMin >= -246 and glyph.yMax <= 996:
                break
            shrink *= 0.96
        if shrink < 1.0:
            shrunk += 1
        glyf[gname] = glyph
        hmtx[gname] = (1000, glyph.xMin)
        replaced += 1

    set_trial_names(target)
    if hasattr(target["maxp"], "recalc"):
        target["maxp"].recalc(target)
    if hasattr(target["head"], "recalc"):
        target["head"].recalc(target)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    target.save(args.output)

    chars = [c for c in CHARSET.read_text(encoding="utf-8") if not c.isspace()]
    covered = sum(1 for c in chars if ord(c) in src_cmap)
    print(f"已生成试验字体：{args.output}")
    print(f"  替换字形 {replaced} 个（其中缩放适配 {shrunk} 个），缺字 {len(missing)} 个")
    print(f"  通用规范汉字覆盖：{covered} / {len(chars)}")
    print(f"  scale-x={args.scale_x}, scale-y={args.scale_y}, shear={args.shear}, center-y={args.center_y}")


if __name__ == "__main__":
    main()
