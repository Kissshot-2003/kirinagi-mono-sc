"""按字符集裁剪字体，减小后续转换与合并的开销。

用法：
    # 只保留 ASCII、标点与指定的汉字
    python build/subset_font.py sources/cjk/SourceHanSansSC-Regular.otf --text-file data/test-chars.txt -o dist/cjk-subset.otf

    # 按 Unicode 范围裁剪
    python build/subset_font.py input.otf --unicodes "0x20-0x7E,0x3000-0x303F" -o out.otf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont


def parse_unicodes(value: str) -> list[int]:
    """解析 "0x20-0x7E,0x4E00" 形式的码位列表。"""
    codepoints: list[int] = []
    for part in value.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            codepoints.extend(range(int(start, 0), int(end, 0) + 1))
        else:
            codepoints.append(int(part, 0))
    return codepoints


def main() -> None:
    parser = argparse.ArgumentParser(description="按字符集裁剪字体")
    parser.add_argument("font", type=Path, help="输入字体")
    parser.add_argument("-o", "--output", required=True, type=Path, help="输出字体")
    parser.add_argument("--text", help="要保留的字符字符串")
    parser.add_argument("--text-file", action="append", dest="text_files", default=[], type=Path, help="要保留的字符文件（UTF-8，可重复）")
    parser.add_argument("--unicodes", help="码位或范围，如 0x20-0x7E,0x4E00-0x9FFF")
    parser.add_argument("--exclude-from", type=Path, help="排除该字体已有的码位，避免合并时出现重复字形")
    parser.add_argument("--drop-tables", default="", help="逗号分隔的要丢弃的表，如 GSUB,GPOS,GDEF")
    args = parser.parse_args()

    text = args.text or ""
    for text_file in args.text_files:
        text += text_file.read_text(encoding="utf-8")
    unicodes = parse_unicodes(args.unicodes) if args.unicodes else []
    if not text and not unicodes:
        raise SystemExit("请用 --text、--text-file 或 --unicodes 指定要保留的字符。")

    if args.exclude_from:
        other = TTFont(args.exclude_from)
        excluded = set(other.getBestCmap() or {})
        text = "".join(char for char in text if ord(char) not in excluded)
        unicodes = [codepoint for codepoint in unicodes if codepoint not in excluded]
        print(f"已排除 {len(excluded)} 个其他字体已有的码位。")

    options = subset.Options()
    options.layout_features = ["*"]
    options.name_IDs = ["*"]
    options.name_legacy = True
    options.name_languages = ["*"]
    options.notdef_outline = True
    options.recalc_bounds = True
    for tag in (item.strip() for item in args.drop_tables.split(",")):
        if tag and tag not in options.drop_tables:
            options.drop_tables.append(tag)

    font = TTFont(args.font)
    subsetter = subset.Subsetter(options=options)
    subsetter.populate(text=text, unicodes=unicodes)
    subsetter.subset(font)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    font.save(args.output)
    print(f"已输出：{args.output}（{len(font.getGlyphOrder())} 个字形）")


if __name__ == "__main__":
    main()
