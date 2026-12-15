"""合并拉丁与汉字基础字体，得到双宽字体。

用法：
    python build/merge_fonts.py --latin sources/latin/Iosevka.ttf --cjk sources/cjk/SourceHanSansSC-Regular.otf

说明：这是一个可运行的起点，不是完整的生产级流水线。
fontTools 的 Merger 能处理 cmap 并集与大部分常见表，但以下问题需要后续处理：

- 两份基础字体的轮廓格式必须一致（同为 TrueType 或同为 CFF），否则先转换
- 字形名冲突与重复轮廓
- 垂直度量（hhea / OS/2）需要按双宽字体重新设定
- 汉字字面框缩放与重心对齐
- 全角标点的来源选择
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.merge import Merger, Options
from fontTools.ttLib import TTFont

from common import ensure_dist


def output_suffix(cjk_path: Path) -> str:
    """按汉字基础字体的轮廓格式决定输出扩展名。"""
    font = TTFont(cjk_path, lazy=True)
    try:
        return ".otf" if "CFF " in font else ".ttf"
    finally:
        font.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="合并拉丁与汉字基础字体")
    parser.add_argument("--latin", required=True, type=Path, help="拉丁等宽基础字体")
    parser.add_argument("--cjk", required=True, type=Path, help="汉字基础字体")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认 dist/merged.<扩展名>）")
    args = parser.parse_args()

    for label, path in (("拉丁", args.latin), ("汉字", args.cjk)):
        if not path.exists():
            raise SystemExit(f"{label}基础字体不存在：{path}")

    output = args.output or (ensure_dist() / f"merged{output_suffix(args.cjk)}")
    output.parent.mkdir(parents=True, exist_ok=True)

    print(f"拉丁：{args.latin}")
    print(f"汉字：{args.cjk}")
    # 竖排表（vhea/vmtx）在横向编程字体中没有用处，
    # 且两份字体不一定都有，合并时会因缺少属性而失败。
    options = Options()
    options.drop_tables = ["vhea", "vmtx"]
    merged = Merger(options).merge([str(args.latin), str(args.cjk)])
    merged.save(output)
    print(f"已输出：{output}")
    print(f"下一步：python build/rename_font.py {output}")


if __name__ == "__main__":
    main()
