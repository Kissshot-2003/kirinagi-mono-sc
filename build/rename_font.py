"""把字体家族名改为雾栀，并写入 OFL 相关元数据。

OFL 要求衍生字体不得使用基础字体的保留字体名，本脚本负责改名。

用法：
    python build/rename_font.py dist/merged.otf -o dist/WuzhiMonoSC-Regular.otf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

from common import ensure_dist, load_names

WINDOWS_EN = (3, 1, 0x409)
WINDOWS_ZH = (3, 1, 0x804)
MAC = (1, 0, 0)


def apply_names(font: TTFont, names: dict) -> None:
    """重写 name 表中的主家族名、子家族名与 PostScript 名。"""
    name_table = font["name"]
    version = names["version"]
    family_en = names["familyEn"]
    family_zh = names["familyZh"]
    style = names["subfamily"]
    postscript = names["postScriptName"]

    for name_id in (1, 2, 3, 4, 5, 6, 16, 17):
        name_table.removeNames(nameID=name_id)

    entries = {
        1: family_en,
        2: style,
        3: f"{version};{names['vendorId']};{postscript}",
        4: f"{family_en} {style}",
        5: f"Version {version}",
        6: postscript,
        16: family_en,
        17: style,
    }
    for name_id, value in entries.items():
        name_table.setName(value, name_id, *WINDOWS_EN)

    # Mac 平台的核心名称，兼容旧软件
    for name_id in (1, 2, 4, 5, 6):
        name_table.setName(entries[name_id], name_id, *MAC)

    # 中文界面下的本地化家族名
    name_table.setName(family_zh, 1, *WINDOWS_ZH)
    name_table.setName(family_zh, 16, *WINDOWS_ZH)

    # 保留并合并基础字体的版权声明（OFL 要求）
    copyright_text = names.get("copyright")
    if copyright_text:
        name_table.removeNames(nameID=0)
        name_table.setName(copyright_text, 0, *WINDOWS_EN)

    font["OS/2"].achVendID = names["vendorId"]
    major, minor, *_ = version.split(".")
    font["head"].fontRevision = float(f"{major}.{minor}")


def default_output(font: TTFont, names: dict) -> Path:
    suffix = ".otf" if "CFF " in font else ".ttf"
    stem = Path(names["fileName"]).stem
    return ensure_dist() / f"{stem}{suffix}"


def main() -> None:
    parser = argparse.ArgumentParser(description="重命名字体家族为雾栀")
    parser.add_argument("font", type=Path, help="输入的字体文件")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认 dist/ 下的雾栀文件名）")
    args = parser.parse_args()

    names = load_names()
    font = TTFont(args.font)
    apply_names(font, names)
    output = args.output or default_output(font, names)
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(f"已输出：{output}")


if __name__ == "__main__":
    main()
