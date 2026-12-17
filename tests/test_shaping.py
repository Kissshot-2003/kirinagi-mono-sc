"""用 HarfBuzz 整形验证雾栀的等宽网格。

用法：
    python tests/test_shaping.py

检查：
- ASCII、数字、空格步进 500
- 汉字与全角标点步进 1000
- 混排字符串总宽度是 500 的整数倍
- 每个字形簇的步进都是 500 或 1000（不存在 250/750 等半格）
- 框线与方块字符步进 500
- 8105 个通用规范汉字逐一为 1000
"""
from __future__ import annotations

from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
CHARSET = ROOT / "data" / "general-standard-8105.txt"
FONTS = [
    "KirinagiMonoSC-Regular.ttf",
    "KirinagiMonoSC-Medium.ttf",
    "KirinagiMonoSC-Bold.ttf",
]

HALF = 500
FULL = 1000

_FONTS: dict[Path, hb.Font] = {}


def get_font(font_path: Path) -> hb.Font:
    """同一字体只加载一次，避免逐字测试时反复打开文件。"""
    if font_path not in _FONTS:
        blob = hb.Blob.from_file_path(str(font_path))
        _FONTS[font_path] = hb.Font(hb.Face(blob))
    return _FONTS[font_path]


def shape(font_path: Path, text: str):
    font = get_font(font_path)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(font, buffer)
    return list(zip(buffer.glyph_infos, buffer.glyph_positions))


def total_advance(font_path: Path, text: str) -> int:
    return sum(position.x_advance for _, position in shape(font_path, text))


def check(font_path: Path) -> list[str]:
    errors: list[str] = []

    def expect(text: str, expected: int, label: str) -> None:
        actual = total_advance(font_path, text)
        if actual != expected:
            errors.append(f"{label}：{text!r} 宽度 {actual}，应为 {expected}")

    expect("a", HALF, "ASCII")
    expect("0", HALF, "数字")
    expect(" ", HALF, "空格")
    expect("中", FULL, "汉字")
    expect("，", FULL, "全角标点")
    expect("─", HALF, "框线")
    expect("a中b", HALF + FULL + HALF, "混排")

    for char in "，。！？；：（）【】《》":
        expect(char, FULL, "全角标点")

    # 每个字形簇的步进必须是半格整数倍
    samples = [
        "The quick brown fox 0123",
        "雾栀等宽新黑编程字体，终端对齐测试。",
        'fn main() { println!("合计 = {total}"); } // 注释',
        "┌─────────┬─────────┐",
        "=> != <= >= ->",
    ]
    for text in samples:
        for info, position in shape(font_path, text):
            if position.x_advance % HALF != 0:
                errors.append(
                    f"簇步进不是半格整数倍：glyph={info.codepoint} "
                    f"advance={position.x_advance} 文本={text!r}"
                )
                break

    # 框线与方块字符
    for codepoint in range(0x2500, 0x25A0):
        char = chr(codepoint)
        info, position = shape(font_path, char)[0]
        if info.codepoint == 0:
            continue
        if position.x_advance != HALF:
            errors.append(f"U+{codepoint:04X} 步进 {position.x_advance}，应为 {HALF}")
            break

    # 8105 个通用规范汉字
    chars = [c for c in CHARSET.read_text(encoding="utf-8") if not c.isspace()]
    for char in chars:
        info, position = shape(font_path, char)[0]
        if info.codepoint == 0:
            errors.append(f"汉字 {char!r} 缺少字形（.notdef）")
        elif position.x_advance != FULL:
            errors.append(f"汉字 {char!r} 宽度 {position.x_advance}，应为 {FULL}")
        if len(errors) > 30:
            errors.append("……错误过多，已停止。")
            break

    return errors


def main() -> int:
    failed = False
    for file in FONTS:
        path = DIST / file
        if not path.exists():
            print(f"SKIP {file}（不存在）")
            failed = True
            continue
        errors = check(path)
        if errors:
            failed = True
            print(f"FAIL {file}")
            for error in errors[:20]:
                print("  -", error)
        else:
            print(f"PASS {file}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
