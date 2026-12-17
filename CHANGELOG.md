# 更新日志（CHANGELOG）

## 0.2.0 — 2026-12-18

### 字形与视觉平衡

- **汉字灰度平衡**：新增 `build/adjust_cjk_weight.py`，用 `skia-pathops` 对汉字轮廓做等距内缩（Regular 2.5 / Medium 2.0 / Bold 5.0 设计单位）。12–16 px 下中拉归一灰度比值从约 1.04–1.15 降至 **0.96–1.02**，代码行与中文注释不再明显一轻一重。
- **汉字居中与溢出修正**：新增 `build/center_cjk.py`，整组汉字回中后中心均值约 `(499.6–499.9, 374.6–375.4)`；原本越出单元格的 U+3031/3032（占比 65.5%）等比缩入格内；8105 个汉字、全角标点与框线全部不越出墨迹格。
- **框线/制表符重建**：新增 `build/normalize_boxdrawing.py`，重建 U+2500–U+257F 共 128 个字形：
  - 浅线厚度 70 / 76 / 82（Regular/Medium/Bold），横竖线一致；
  - 粗线 136 / 148 / 160，横竖线一致；
  - 双线间隙统一 56，双线内外条按同厚度生成；
  - 四角圆弧统一半径 250、线宽等于浅线；
  - 对角线裁剪进 `[0,500]×[-250,1000]` 单元格，不再外溢；
  - Bold 粗线厚度从旧版竖 180 / 横 154 降到统一 160，不再过度膨胀。
- **拉丁细节**：新增 `build/polish_latin.py`：小写 `a–z` 墨迹横向 ×1.03（步进仍 500）；ASCII/弯引号 `" ' ‘ ’ “ ”` 统一到 `y=434..793`，解决单双引号及开闭引号高低错落。
- **数字与括号复核**：0–9 步进 500、高度层统一（平顶 735 / 圆顶 743）；6/9 水平范围一致；`()`、`[]`、`{}` 垂直中心统一为 340。

### 提示与渲染

- **统一 TrueType hinting**：新增 `build/hint_ttf.py`，合并后用 `ttfautohint 1.8.4`（`-a nnn -l 6 -r 50 -G 200 -n`）为全字体生成指令；汉字此前零 hinting，现覆盖 8068–8100/8105，ASCII 92/94（空格无轮廓），框线 128/128。
- 10 / 12 / 14 / 16 px 渲染回归（`tests/test_rendering.py`）：等宽网格、框线实线/双线/粗线无断列、竖线 1.25em 堆叠无断行、易混字符 IoU 与灰度平衡全部通过。

### 工程、元数据与发布

- 新增统一入口 `build/build.py`；`build/build.ps1` 改为转发脚本，Windows / macOS / Linux 共用同一流程。
- 新增 `build/fetch_sources.py` 一键下载并解压 Iosevka 34.9.2 与未来荧黑 0.93。
- 新增 `build/flatten_nested.py`：展开 544 个嵌套复合字形。
- 新增 `build/finalize.py`：`post` 3.0 去字形名、`head.flags` bit 3（整数 PPEM）、U+1CEB3 零宽基字符补为 500 步进。
- `rename_font.py`：
  - 清洗 GSUB `FeatureParams` 对 nameID 257–275 的残留引用，修复 TTX roundtrip 缺失 name 告警；
  - 不再写入 Mac platform 1 名称记录；
  - Medium（500）设置 `fsSelection.REGULAR` 位，满足 OpenType/FontBakery 校验（字重区分仍由 `usWeightClass=500` 承担）。
- 新增 `build/validate.py` 校验项：框线规范、全角/汉字/框线越界、汉字中心均值、引号/括号/数字对齐、易混字符轮廓差异、TrueType hinting 覆盖率、字重/命名元数据。
- 新增 `build/check_fontbakery.py` 质量门：FontBakery universal 在排除有意保留的 `file_size` 大体积阈值后 **0 FAIL**（仅剩 WARN 级建议）。
- 新增 `tests/test_rendering.py`（Pillow 渲染层回归，可 `--preview` 生成 `tests/preview.png`）与 `.github/workflows/quality.yml`。
- 扩充 `build/make_specimen.py` 样张与 `tests/preview.png` 预览图；发布包版本更新为 `KirinagiMonoSC-0.2.0.zip`。
- 文档：重构 `README.md`，新增 `CHANGELOG.md`、`TEST.md`、`docs/missing-chars.md`，更新设计纲要、路线图与交接记录。

### 兼容性 / 已知取舍

- 成品字体体积约 15.5–16.4 MB，高于 FontBakery 默认 9 MB 阈值（8105 汉字 × 三字重 + CJK hinting 的取舍），已在质量门中显式排除并记录于 `TEST.md`。
- 不再写入 Mac platform 1 名称记录；现代 Windows/macOS 读取 Windows Unicode 名称记录。
- `post` 表改为 3.0，成品不保存 PostScript 字形名（不影响 cmap/排版/OpenType 特性）。
- 只覆盖《通用规范汉字表》8105 字；扩展 A/B 其它字、半角假名、兼容汉字、竖排与连字未纳入（详见 `docs/missing-chars.md`）。

## 0.1.0 — 2026-12-17

- 首个公开版本：Iosevka 34.9.2 拉丁 + 未来荧黑 0.93 汉字，Regular / Medium / Bold 三字重。
- 覆盖 ASCII、Latin-1、框线/方块、全角标点与 8105 个通用规范汉字；UPM 1000，拉丁 500 / 汉字 1000。
- 汉字长宽比 x1.03 / y0.834（`center-y=318`）、`tolerance 8` 几何化；行框 1000 / -250 / 0。
- 命名定为 `Kirinagi Mono SC` / `雾栀等宽新黑`；OFL 1.1 合规复核；发布 `KirinagiMonoSC-0.1.0.zip`。
