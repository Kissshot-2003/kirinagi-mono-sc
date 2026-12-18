# -*- coding: utf-8 -*-
import sys
from fontTools.ttLib import TTFont
sys.stdout.reconfigure(encoding='utf-8')
f = TTFont(r'C:\通用工程\雾栀字体\dist\KirinagiMonoSC-Regular.ttf')
cm = set(f.getBestCmap())
def missing(lo, hi):
    return [cp for cp in range(lo, hi + 1) if cp not in cm]
blocks = [
    ('ASCII 0x20-0x7E', 0x20, 0x7E),
    ('Latin-1 增补 0xA0-0xFF', 0xA0, 0xFF),
    ('常用标点 0x2000-0x206F', 0x2000, 0x206F),
    ('CJK 标点 0x3000-0x303F', 0x3000, 0x303F),
    ('全角 ASCII 0xFF01-0xFF60', 0xFF01, 0xFF60),
    ('半角片假名 0xFF61-0xFF9F', 0xFF61, 0xFF9F),
    ('框线 0x2500-0x257F', 0x2500, 0x257F),
    ('方块元素 0x2580-0x259F', 0x2580, 0x259F),
    ('几何图形 0x25A0-0x25FF', 0x25A0, 0x25FF),
    ('CJK 扩展 A 0x3400-0x4DBF', 0x3400, 0x4DBF),
    ('CJK 基本区 0x4E00-0x9FFF', 0x4E00, 0x9FFF),
    ('CJK 兼容表意 0xF900-0xFAFF', 0xF900, 0xFAFF),
    ('CJK 扩展 B 0x20000-0x2A6DF', 0x20000, 0x2A6DF),
    ('Powerline 0xE0A0-0xE0D7', 0xE0A0, 0xE0D7),
    ('Nerd Fonts 图标区 0xF000-0xF0FF', 0xF000, 0xF0FF),
]
for label, lo, hi in blocks:
    miss = missing(lo, hi)
    print(f'{label}: 覆盖 {hi-lo+1-len(miss)}/{hi-lo+1}，缺 {len(miss)}')
    if 0 < len(miss) <= 30:
        print('   ' + ' '.join(f'U+{cp:04X}' for cp in miss))
print('总码位', len(cm))
