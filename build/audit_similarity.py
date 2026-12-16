"""与本地字体做字形相似度对比，并检查名称表的来源信息。

方法：对每个样字用 Pillow 渲染成灰度图，裁到墨迹边界，缩放到 128×128，
再计算墨迹掩码的 IoU（交并比）。结果只是技术参考，不构成法律意见。

用法：
    python build/audit_similarity.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

from common import ROOT

OUR_FONT = ROOT / "dist" / "KirinagiMonoSC-Regular.ttf"

CJK_SAMPLE = "中国永的一人大字体"
LATIN_SAMPLE = "age m0O1lI"

CANDIDATES = [
    ("Sarasa Mono SC", Path(r"C:\Users\karl2\WorkBuddy\2026-12-15-18-45-43\font-work\src\SarasaMonoSC-Regular.ttf"), 0),
    ("洛橙等宽", Path(r"C:\Users\karl2\WorkBuddy\2026-12-15-18-45-43\font-work\dist\LuochengMono-Regular.ttf"), 0),
    ("微软雅黑", Path(r"C:\Windows\Fonts\msyh.ttc"), 0),
    ("等线", Path(r"C:\Windows\Fonts\Deng.ttf"), 0),
    ("黑体 SimHei", Path(r"C:\Windows\Fonts\simhei.ttf"), 0),
    ("宋体 SimSun", Path(r"C:\Windows\Fonts\simsun.ttc"), 0),
    ("Consolas", Path(r"C:\Windows\Fonts\consola.ttf"), 0),
]

# 不应出现在 name 表中的其他字体/厂商名（Adobe 等基础字体版权方除外）
NAME_BLACKLIST = ["Sarasa", "Luocheng", "Microsoft", "Apple", "Google", "Glow", "Wuzhi"]

SIZE = 256
NORMALIZED = 128
INK_THRESHOLD = 96


def render(path: Path, index: int, char: str) -> Image.Image | None:
    try:
        font = ImageFont.truetype(str(path), SIZE, index=index)
    except OSError:
        return None
    image = Image.new("L", (SIZE * 2, SIZE * 2), 0)
    draw = ImageDraw.Draw(image)
    draw.text((SIZE // 2, SIZE // 2), char, font=font, fill=255)
    bbox = image.getbbox()
    if not bbox:
        return None
    return image.crop(bbox).resize((NORMALIZED, NORMALIZED), Image.LANCZOS)


def mask(image: Image.Image) -> bytes:
    return image.point(lambda value: 255 if value > INK_THRESHOLD else 0).tobytes()


def iou(a: Image.Image, b: Image.Image) -> float:
    ma, mb = mask(a), mask(b)
    intersection = sum(1 for pa, pb in zip(ma, mb) if pa and pb)
    union = sum(1 for pa, pb in zip(ma, mb) if pa or pb)
    return intersection / union if union else 0.0


def average_iou(font_path: Path, index: int, sample: str) -> float | None:
    ours = TTFont(OUR_FONT)
    ours_cmap = ours.getBestCmap()
    scores = []
    for char in sample:
        if ord(char) not in ours_cmap:
            continue
        a = render(OUR_FONT, 0, char)
        b = render(font_path, index, char)
        if a is None or b is None:
            continue
        scores.append(iou(a, b))
    return sum(scores) / len(scores) if scores else None


def check_names() -> list[str]:
    issues = []
    font = TTFont(OUR_FONT)
    for record in font["name"].names:
        if record.nameID in (0, 7, 8, 9, 11, 12, 13, 14):
            continue
        try:
            value = record.toUnicode()
        except UnicodeDecodeError:
            continue
        for word in NAME_BLACKLIST:
            if word.lower() in value.lower():
                issues.append(f"nameID {record.nameID} 含“{word}”：{value}")
    return issues


def main() -> None:
    print(f"基准字体：{OUR_FONT.name}\n")
    print(f"{'对比字体':16s} {'CJK IoU':>8s} {'拉丁 IoU':>8s}")
    print("-" * 40)
    for label, path, index in CANDIDATES:
        if not path.exists():
            print(f"{label:16s} {'（文件不存在）':>8s}")
            continue
        cjk = average_iou(path, index, CJK_SAMPLE)
        latin = average_iou(path, index, LATIN_SAMPLE)
        cjk_text = f"{cjk:.3f}" if cjk is not None else "–"
        latin_text = f"{latin:.3f}" if latin is not None else "–"
        print(f"{label:16s} {cjk_text:>8s} {latin_text:>8s}")

    print("\n名称表来源检查：")
    issues = check_names()
    if issues:
        for issue in issues:
            print("  -", issue)
    else:
        print("  未发现其他字体/厂商名。")


if __name__ == "__main__":
    main()
