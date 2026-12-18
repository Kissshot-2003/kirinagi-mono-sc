"""把字体家族名改为雾栀，并写入 OFL 相关元数据与字重信息。

OFL 要求衍生字体不得使用基础字体的保留字体名，本脚本负责改名。

用法：
    python build/rename_font.py dist/merged.ttf -o dist/KirinagiMonoSC-Regular.ttf
    python build/rename_font.py dist/merged-bold.ttf -o dist/KirinagiMonoSC-Bold.ttf --style Bold --style-zh 粗体 --postscript KirinagiMonoSC-Bold --weight-class 700
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

from common import ensure_dist, load_names

WINDOWS_EN = (3, 1, 0x409)
WINDOWS_ZH = (3, 1, 0x804)
MAC = (1, 0, 0)

FS_SELECTION_BOLD = 1 << 5
FS_SELECTION_REGULAR = 1 << 6


def apply_names(
    font: TTFont,
    names: dict,
    style: str,
    style_zh: str,
    postscript: str,
    weight_class: int,
) -> None:
    """重写 name 表、字重与粗体位。"""
    name_table = font["name"]
    # 丢弃旧的 Mac 平台记录：其中常含无法用 Mac Roman 编码的本地化名称
    name_table.removeNames(platformID=1)
    version = names["version"]
    family_en = names["familyEn"]
    family_zh = names["familyZh"]

    for name_id in (1, 2, 3, 4, 5, 6, 8, 9, 10, 16, 17, 21, 22):
        name_table.removeNames(nameID=name_id)
    # 清除基础字体继承的字体特定名称（256+，如 Iosevka 的 ssXX 样式名，其中引用了其他字体名）
    for name_id in {record.nameID for record in name_table.names if record.nameID >= 256}:
        name_table.removeNames(nameID=name_id)
    # 同步清除 GSUB/GPOS 特性参数里对 256+ nameID 的引用（ttfautohint / ttx 往返会报缺失告警）
    for table_tag in ("GSUB", "GPOS"):
        if table_tag not in font:
            continue
        feature_list = getattr(font[table_tag].table, "FeatureList", None)
        if not feature_list:
            continue
        for record in feature_list.FeatureRecord:
            params = getattr(record.Feature, "FeatureParams", None)
            name_id = getattr(params, "UINameID", None)
            if name_id is not None and name_id >= 256:
                record.Feature.FeatureParams = None

    entries = {
        1: family_en,
        2: style,
        3: f"{version};{names['vendorId']};{postscript}",
        4: f"{family_en} {style}",
        5: f"Version {version}",
        6: postscript,
        8: names.get("manufacturer") or "Kirinagi (雾栀) Font Project",
        9: names.get("designer") or "Kirinagi (雾栀) Font Project",
        10: names.get("descriptionEn") or "Kirinagi Mono SC is a monospaced neo-grotesque sans-serif programming font for Chinese.",
        16: family_en,
        17: style,
    }
    for name_id, value in entries.items():
        name_table.setName(value, name_id, *WINDOWS_EN)

    # 现代 macOS / Windows 均读取 Windows Unicode 名称记录；
    # 不再写入 Mac platform 1 记录（FontBakery no_mac_entries 检查要求）。

    # 中文界面下的本地化名称与描述
    name_table.setName(family_zh, 1, *WINDOWS_ZH)
    name_table.setName(family_zh, 16, *WINDOWS_ZH)
    name_table.setName(f"{family_zh} {style_zh}", 4, *WINDOWS_ZH)
    name_table.setName(style_zh, 17, *WINDOWS_ZH)
    description_zh = names.get("descriptionZh")
    if description_zh:
        name_table.setName(description_zh, 10, *WINDOWS_ZH)

    # 保留并合并基础字体的版权声明（OFL 要求）
    copyright_text = names.get("copyright")
    if copyright_text:
        name_table.removeNames(nameID=0)
        name_table.setName(copyright_text, 0, *WINDOWS_EN)

    os2 = font["OS/2"]
    os2.achVendID = names["vendorId"]
    os2.usWeightClass = weight_class
    # 声明简体中文（936）与繁体中文（950）代码页，老式 GDI 应用与字体回退据此选用字体
    os2.ulCodePageRange1 |= (1 << 18) | (1 << 20)
    # 非粗体、非斜体样式（Regular/Medium）置 REGULAR 位，满足 OpenType/FontBakery 校验；
    # 字重区分仍由 OS/2.usWeightClass = 400 / 500 / 700 承担。
    if weight_class >= 600:
        os2.fsSelection = (os2.fsSelection | FS_SELECTION_BOLD) & ~FS_SELECTION_REGULAR
    else:
        os2.fsSelection = (os2.fsSelection & ~FS_SELECTION_BOLD) | FS_SELECTION_REGULAR

    head = font["head"]
    if weight_class >= 600:
        head.macStyle |= 1
    else:
        head.macStyle &= ~1
    major, minor, *_ = version.split(".")
    head.fontRevision = float(f"{major}.{minor}")


def default_output(font: TTFont, postscript: str) -> Path:
    suffix = ".otf" if "CFF " in font else ".ttf"
    return ensure_dist() / f"{postscript}{suffix}"


def main() -> None:
    parser = argparse.ArgumentParser(description="重命名字体家族为雾栀")
    parser.add_argument("font", type=Path, help="输入的字体文件")
    parser.add_argument("-o", "--output", type=Path, help="输出路径")
    parser.add_argument("--style", help="子家族名，如 Regular / Medium / Bold")
    parser.add_argument("--style-zh", help="中文子家族名，如 常规 / 中等 / 粗体")
    parser.add_argument("--postscript", help="PostScript 名")
    parser.add_argument("--weight-class", type=int, help="OS/2 字重，如 400 / 500 / 700")
    args = parser.parse_args()

    names = load_names()
    style = args.style or names["subfamily"]
    style_zh = args.style_zh or style
    postscript = args.postscript or names["postScriptName"]
    weight_class = args.weight_class or 400

    font = TTFont(args.font)
    apply_names(font, names, style, style_zh, postscript, weight_class)
    output = args.output or default_output(font, postscript)
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(f"已输出：{output}")


if __name__ == "__main__":
    main()
