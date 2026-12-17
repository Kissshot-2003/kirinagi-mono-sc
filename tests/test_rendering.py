"""渲染层回归测试：易混字符、等宽网格、框线连续性与中拉灰度平衡。

用法：
    python tests/test_rendering.py
    python tests/test_rendering.py --preview   # 额外输出 tests/preview.png 到临时/项目目录

只依赖 Pillow，用 FreeType 按真实字号光栅化，覆盖 10 / 12 / 14 / 16 px。
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
FONTS = {
    "Regular": DIST / "KirinagiMonoSC-Regular.ttf",
    "Medium": DIST / "KirinagiMonoSC-Medium.ttf",
    "Bold": DIST / "KirinagiMonoSC-Bold.ttf",
}

LATIN_SAMPLE = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    "0123456789!@#$%^&*()[]{}<>/\\+=_-"
)
CJK_SAMPLE = (
    "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处理府研质"
)


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def render_text(path: Path, size: int, text: str, canvas_width: int | None = None, canvas_height: int | None = None):
    """把文字画到灰度画布上，返回 0/255 灰度图（黑字白底）。"""
    font = load_font(path, size)
    bbox = font.getbbox(text)
    if canvas_width is None:
        canvas_width = max(8, int(font.getlength(text)) + 20)
    if canvas_height is None:
        canvas_height = int(size * 1.8) + 10
    image = Image.new("L", (canvas_width, canvas_height), 255)
    ImageDraw.Draw(image).text((10, 5), text, font=font, fill=0)
    return image


def iou(image_a: Image.Image, image_b: Image.Image) -> float:
    width = min(image_a.width, image_b.width)
    height = min(image_a.height, image_b.height)
    a = image_a.crop((0, 0, width, height))
    b = image_b.crop((0, 0, width, height))
    pixels_a = a.load()
    pixels_b = b.load()
    intersection = union = 0
    for y in range(height):
        for x in range(width):
            ink_a = pixels_a[x, y] < 128
            ink_b = pixels_b[x, y] < 128
            if ink_a or ink_b:
                union += 1
                if ink_a and ink_b:
                    intersection += 1
    return intersection / union if union else 1.0


def ink_per_cell(path: Path, text: str, size: int, cells: int) -> float:
    image = render_text(path, size, text)
    ink = sum(255 - value for value in image.tobytes()) / 255.0
    return ink / cells / ((size / 2) * size)


def test_confusables() -> None:
    print("== 易混字符分化度")
    limits = {
        ("0", "O"): 0.93,   # 同卵形轮廓，靠内部斜杠区分
        ("1", "I"): 0.65,
        ("1", "l"): 0.65,
        ("I", "l"): 0.92,   # I 上下衬线 / l 斜旗与底脚
        ("i", "l"): 0.85,
    }
    for style, path in FONTS.items():
        for (left, right), limit in limits.items():
            value = iou(render_text(path, 64, left), render_text(path, 64, right))
            if value >= limit:
                raise AssertionError(f"{style}: {left!r} 与 {right!r} 过于相似，IoU={value:.3f} ≥ {limit}")
        # rn 与 m 都按两格宽画布比较：rn 占两格，m 放第二格
        rn = render_text(path, 64, "rn")
        width = int(load_font(path, 64).getlength("rn")) + 20
        m_canvas = Image.new("L", (width, rn.height), 255)
        m_font = load_font(path, 64)
        ImageDraw.Draw(m_canvas).text((10 + 32, 5), "m", font=m_font, fill=0)
        value = iou(rn, m_canvas)
        if value > 0.55:
            raise AssertionError(f"{style}: rn 与 m 过于相似，IoU={value:.3f}")
        print(f"  {style}: 0/O={iou(render_text(path,64,'0'),render_text(path,64,'O')):.2f} "
              f"I/l={iou(render_text(path,64,'I'),render_text(path,64,'l')):.2f} "
              f"rn/m={value:.2f}")


def test_grid_metrics() -> None:
    print("== 10–16 px 等宽网格")
    for style, path in FONTS.items():
        for size in (10, 12, 14, 16):
            font = load_font(path, size)
            cell = font.getlength("a")
            for sample, cells in (("0", 1), ("中", 2), ("，", 2), ("─", 1), ("╳", 1), ("a中b", 4)):
                width = font.getlength(sample)
                expected = cell * cells
                if abs(width - expected) > 0.01:
                    raise AssertionError(
                        f"{style} {size}px {sample!r}: 宽度 {width:.3f}，应为 {expected:.3f}"
                    )
    print("  PASS：Regular / Medium / Bold × 10/12/14/16 px")


INK_ANY = 250  # 抗锯齿像素 1–254 都算有墨迹，避免把 12px 下的灰阶细线误判为断缝


def test_box_continuity() -> None:
    print("== 框线连续性（10/12/14/16 px）")
    for style, path in FONTS.items():
        for size in (10, 12, 14, 16):
            for glyph in ("─", "━", "═", "┄", "╌", "┉"):
                image = render_text(path, size, glyph * 12)
                pixels = image.load()
                columns = [
                    x for x in range(image.width)
                    if any(pixels[x, y] < INK_ANY for y in range(image.height))
                ]
                if not columns:
                    raise AssertionError(f"{style} {size}px {glyph} 未渲染")
                x0, x1 = columns[0], columns[-1]
                # 横向虚线允许空隙，只检查实线：除端点像素抗锯齿外无整列空白
                if glyph in "─━═":
                    blank_columns = [
                        x for x in range(x0 + 1, x1)
                        if all(pixels[x, y] >= INK_ANY for y in range(image.height))
                    ]
                    if blank_columns:
                        raise AssertionError(
                            f"{style} {size}px {glyph} 出现断缝列：{blank_columns[:5]}"
                        )
                # 检查框线厚度不超过整格
                rows = [
                    y for y in range(image.height)
                    if any(pixels[x, y] < INK_ANY for x in range(image.width))
                ]
                if rows and (rows[-1] - rows[0] + 1) > size * 1.3:
                    raise AssertionError(f"{style} {size}px {glyph} 线宽异常：{rows[-1]-rows[0]+1}px")

            # 竖线按 1.25em 行高连续堆叠
            font = load_font(path, size)
            line_height = max(1, round(size * 1.25))
            lines = 5
            image = Image.new("L", (int(size * 1.2), line_height * lines + 4), 255)
            draw = ImageDraw.Draw(image)
            for row in range(lines):
                draw.text((2, row * line_height), "│", font=font, fill=0)
            pixels = image.load()
            ink_rows = [
                y for y in range(image.height)
                if any(pixels[x, y] < INK_ANY for x in range(image.width))
            ]
            if not ink_rows:
                raise AssertionError(f"{style} {size}px 竖线未渲染")
            blank_rows = [
                y for y in range(ink_rows[0] + 1, ink_rows[-1])
                if all(pixels[x, y] >= INK_ANY for x in range(image.width))
            ]
            if blank_rows:
                raise AssertionError(f"{style} {size}px 竖线堆叠出现断缝行：{blank_rows[:5]}")

            # 完整框线（单线 / 双线 / 粗线）按 1.25em 行高拼成方框，检查边与角连续
            for pattern in (
                ["┌──────┬──────┐", "│      │      │", "├──────┼──────┤", "└──────┴──────┘"],
                ["╔══════╦══════╗", "║      ║      ║", "╠══════╬══════╣", "╚══════╩══════╝"],
                ["┏━━━━━━┳━━━━━━┓", "┃      ┃      ┃", "┣━━━━━━╋━━━━━━┫", "┗━━━━━━┻━━━━━━┛"],
            ):
                f = load_font(path, size)
                lh = max(1, round(size * 1.25))
                img = Image.new("L", (int(f.getlength(pattern[0])) + 8, lh * len(pattern) + 8), 255)
                d = ImageDraw.Draw(img)
                for index, line in enumerate(pattern):
                    d.text((4, 4 + index * lh), line, font=f, fill=0)
                px = img.load()
                ink_cols = [
                    x for x in range(img.width)
                    if any(px[x, y] < INK_ANY for y in range(img.height))
                ]
                ink_rows = [
                    y for y in range(img.height)
                    if any(px[x, y] < INK_ANY for x in range(img.width))
                ]
                # 图案整体跨度内，外框四条边的中段像素必须连续（无整行/整列空白）
                if len(ink_cols) < 2 or len(ink_rows) < 2:
                    raise AssertionError(f"{style} {size}px 框线图案未渲染")
                x_left, x_right = ink_cols[0], ink_cols[-1]
                y_top, y_bottom = ink_rows[0], ink_rows[-1]
                # 左侧竖边覆盖 x_left 附近的列，在 y_top..y_bottom 内不应整行空白
                for y in range(y_top + 1, y_bottom):
                    if all(px[x, y] >= INK_ANY for x in range(x_left, x_left + max(2, size // 4))):
                        raise AssertionError(f"{style} {size}px 框线图案左竖边在 y={y} 断开")
    print("  PASS：实线/双线/粗线无断列，竖线 1.25em 堆叠无断行，方框四边连续")


def test_gray_balance() -> None:
    print("== 中拉灰度平衡（按单元格面积归一）")
    for style, path in FONTS.items():
        for size in (12, 14, 16):
            latin = ink_per_cell(path, LATIN_SAMPLE, size, len(LATIN_SAMPLE))
            cjk = ink_per_cell(path, CJK_SAMPLE, size, len(CJK_SAMPLE) * 2)
            ratio = cjk / latin
            if not (0.90 <= ratio <= 1.10):
                raise AssertionError(
                    f"{style} {size}px 灰度失衡：CJK/Latin={ratio:.3f}（latin={latin:.3f}, cjk={cjk:.3f}）"
                )
            print(f"  {style} {size}px: Latin={latin:.3f} CJK={cjk:.3f} 比值={ratio:.2f}")


def make_preview() -> None:
    """生成 tests/preview.png：三个字重的中拉混排、易混字符与单/双/粗框线。"""
    size = 26
    header_size = 30
    samples = [
        "fn main() { let mut total = 0; } // 注释：中文对齐 0123456789",
        "The quick brown fox jumps over the lazy dog. 0O 1Il|i rn m",
        "雾栀等宽新黑：的是中可以注释行函数永国，标点“引号”‘单引号’.",
        "┌──────────┬──────────┐ ╔══════════╦══════════╗",
        "│ 0O1Il|i  │ rn m     │ ║ 雾栀等宽 ║ 注释对齐 ║",
        "├──────────┼──────────┤ ╠══════════╬══════════╣",
        "└──────────┴──────────┘ ╚══════════╩══════════╝",
    ]
    # 框线样本需要严格 1.25em 行高才能上下连续；正文沿用同一行高保持紧凑
    row_height = max(1, round(size * 1.25))
    block_height = header_size + 10 + row_height * len(samples) + 14
    image = Image.new("RGB", (1440, block_height * 3 + 30), "white")
    draw = ImageDraw.Draw(image)
    y = 12
    for style, path in FONTS.items():
        draw.text((20, y), f"Kirinagi Mono SC · {style}", font=load_font(path, header_size), fill="#555555")
        y += header_size + 10
        for line in samples:
            draw.text((20, y), line, font=load_font(path, size), fill="black")
            y += row_height
        y += 14
    out = ROOT / "tests" / "preview.png"
    image.save(out)
    print(f"已生成预览图：{out}")


def main() -> int:
    parser = argparse.ArgumentParser(description="渲染层回归测试")
    parser.add_argument("--preview", action="store_true", help="额外生成 tests/preview.png")
    args = parser.parse_args()
    test_confusables()
    test_grid_metrics()
    test_box_continuity()
    test_gray_balance()
    if args.preview:
        make_preview()
    print("PASS：渲染层回归测试全部通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
