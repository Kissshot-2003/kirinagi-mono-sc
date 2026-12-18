"""发布前收尾：post 去字形名、head 整数 PPEM 标志、修正个别零宽符号。

- post.formatType = 3.0：成品不再保存冗余字形名（Iosevka/CJK 源混合命名无法全部满足
  PostScript 命名规则），同时缩小体积；
- head.flags bit 3：启用 hinting 后按规范要求强制整数 PPEM；
- U+1CEB3（BLACK RIGHT TRIANGLE CARET）在基础字体里为零宽，补成 500 半格步进，
  避免「零宽基字符」问题。

用法：
    python build/finalize.py dist/KirinagiMonoSC-Regular.ttf
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

FORCE_INTEGER_PPEM = 1 << 3
ZERO_WIDTH_FIXES = {0x1CEB3: 500}


def main() -> None:
    parser = argparse.ArgumentParser(description="发布前字体表收尾")
    parser.add_argument("font", type=Path, help="输入 TTF")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    args = parser.parse_args()

    font = TTFont(args.font)
    post = font["post"]
    post.isFixedPitch = 1
    if post.formatType != 3.0:
        post.formatType = 3.0
        post.extraNames = []
        post.mapping = {}

    head = font["head"]
    head.flags = head.flags | FORCE_INTEGER_PPEM

    cmap = font.getBestCmap() or {}
    hmtx = font["hmtx"]
    fixed = []
    for codepoint, advance in ZERO_WIDTH_FIXES.items():
        name = cmap.get(codepoint)
        if not name:
            continue
        old_advance, lsb = hmtx[name]
        if old_advance == 0:
            hmtx[name] = (advance, lsb)
            fixed.append(f"U+{codepoint:04X}: 0→{advance}")

    # 保险起见清掉 name 表中 256+ 的残留记录
    name_table = font["name"]
    high_ids = {record.nameID for record in name_table.names if record.nameID >= 256}
    for name_id in high_ids:
        name_table.removeNames(nameID=name_id)

    output = args.output or args.font
    output.parent.mkdir(parents=True, exist_ok=True)
    font.save(output)
    print(
        f"收尾完成：post=3.0，head.flags=0x{head.flags:X}，"
        f"步进修正 {fixed or '无'}，清理 nameID≥256 {len(high_ids)} 个 → {output}"
    )


if __name__ == "__main__":
    main()
