# 测试与验收记录（0.2.0）

> 环境：Windows，Python 3.14.8，fontTools 4.63.0，uharfbuzz 0.57.0，Pillow 12.2.0，
> ttfautohint 1.8.4.16，skia-pathops 0.9.2，FontBakery 1.1.0，Playwright 1.66.0。
> 日期：2026-12-18（最终结果以本次 0.2.0 构建为准）。

## 1. 质量门总览

| 测试 | 覆盖 | 结果 |
|---|---|---|
| `python build/validate.py dist/KirinagiMonoSC-*.ttf` | UPM/步进、框线规范、越界、CJK 居中、引号/括号/数字、易混轮廓、hinting 覆盖、命名与保留名 | PASS ×3 |
| `python tests/test_shaping.py` | HarfBuzz 整形：ASCII/汉字/框线/混排与 8105 汉字逐一 1000 | PASS ×3 |
| `python tests/test_rendering.py --preview` | FreeType 10–16 px 渲染：易混 IoU、网格、框线连续、中拉灰度 | PASS ×3 |
| `python tests/test_browser_load.py` | Edge/Chromium OTS 加载、16 px 宽度实测 | PASS ×3（latin10=cjk5=box10=80px） |
| `pwsh -NoProfile -File tests/test_windows_gdi.ps1` | GDI+ 私有加载、18 px 测量、样张渲染 | PASS（10 拉丁 90.0px = 5 汉字 90.0px） |
| `python build/check_fontbakery.py` | FontBakery universal（排除 `file_size`） | PASS，0 FAIL |
| `fontbakery check-universal` 全量 | 352+ 项 universal 检查 | 仅 `file_size` FAIL（见已知问题） |

## 2. validate.py 输出摘要

| 项目 | Regular | Medium | Bold |
|---|---:|---:|---:|
| 码位数 | 16,027 | 16,027 | 16,027 |
| 字形数 | 57,433 | 57,433 | 57,427 |
| 汉字中心均值 x / y | 499.86 / 375.36 | 499.60 / 374.94 | 499.65 / 374.58 |
| 汉字中心均值 σx / σy | 10.2 / 7.6 | 10.1 / 7.4 | 10.1 / 7.1 |
| CJK hint 覆盖 | 8100/8105 | 8098/8105 | 8068/8105 |
| ASCII hint 覆盖 | 92/94 | 92/94 | 92/94 |
| 框线 hint 覆盖 | 128/128 | 128/128 | 128/128 |
| 框线越界 / 全角越界 / 汉字越界 | 0 | 0 | 0 |

> ASCII 分母 94 为非空字符数（空格等无轮廓）；CJK 分母含 8105 个规范汉字中所有非空字形。

## 3. 框线规范实测

| 项目 | Regular | Medium | Bold |
|---|---:|---:|---:|
| 浅线厚度（横/竖一致） | 70 | 76 | 82 |
| 粗线厚度（横/竖一致） | 136 | 148 | 160 |
| 双线间隙 | 56 | 56 | 56 |
| 双线总高/宽 `2T+G` | 196 | 208 | 220 |
| 圆弧线宽 | 70 | 76 | 82 |
| 线宽较旧版（竖/横） | 70→70 / 62→70 | 78→76 / 68→76 | 90→82 / 78→82 |

- 全部 128 个 U+2500–U+257F 码位存在、步进 500，墨迹范围均在 `[0,500] × [-250,1000]`。
- 对角线 U+2571–2573 由旧版 `(-32,-262)-(532,1012)` 裁剪为精确单元格大小，不再溢出格线。
- `tests/test_rendering.py` 在 10/12/14/16 px 下验证：
  - `─`、`━`、`═` 横向连续无空列；
  - `│` 按 1.25 em 行高堆叠无空行；
  - `┌─┬─┐` 单线、`╔═╦═╗` 双线、`┏━┳━┓` 粗线方框四边连续；
  - 虚线 `┄ ╌ ┉` 正常渲染。

## 4. 中拉灰度平衡（按单元格面积归一，测试脚本输出）

| 字重 / 字号 | 拉丁墨量/格 | 汉字墨量/格 | CJK/Latin |
|---|---:|---:|---:|
| Regular 12 px | 0.233 | 0.224 | 0.96 |
| Regular 14 px | 0.224 | 0.223 | 1.00 |
| Regular 16 px | 0.226 | 0.224 | 0.99 |
| Medium 12 px | 0.263 | 0.255 | 0.97 |
| Medium 14 px | 0.252 | 0.255 | 1.01 |
| Medium 16 px | 0.256 | 0.254 | 0.99 |
| Bold 12 px | 0.312 | 0.306 | 0.98 |
| Bold 14 px | 0.299 | 0.305 | 1.02 |
| Bold 16 px | 0.302 | 0.305 | 1.01 |

优化前（0.1.0，未来荧黑原字重 + 无 CJK hinting）：同口径比值约 Regular 1.04–1.08、Medium 1.03–1.07、Bold 1.10–1.15。
轮廓内缩参数记录在 `config/metrics.json` 的 `cjkErode`（2.5 / 2.0 / 5.0）。

## 5. 易混字符与标点（64 px 像素 IoU）

| 字重 | 0/O | 1/I | 1/l | I/l | i/l | rn/m（2 格画布） |
|---|---:|---:|---:|---:|---:|---:|
| Regular | 0.88 | 0.41 | 0.46 | 0.81 | 0.72 | 0.35 |
| Medium | 0.88 | 0.41 | 0.41 | 0.89 | 0.74 | 0.31 |
| Bold | 0.90 | 0.50 | 0.52 | 0.84 | 0.76 | 0.37 |

- 上述均为不同字形；`0` 的斜杠在 12–16 px 下保持可见，`1` 带斜旗与底脚、`I` 上下横衬线、`l` 斜旗加底脚/弯尾，`rn` 两格明显比单个 `m` 更宽。
- 引号 `" ' “ ” ‘ ’`：三字重统一 `y=434..793`；括号 `()` `[]` `{}`：三字重垂直中心均 340，同对 yMin/yMax 一致（`()` -161..841、`[]` -143..823、`{}` -153..833）。
- 数字 0–9：步进 500；平顶/平底 735/0，圆顶/圆底 743/-8；6 与 9 水平范围完全一致。
- 小写收紧：`a–z` 墨迹 x ×1.03，步进保持 500；`rn` 视觉间距收紧约 11 设计单位。

## 6. 渲染回归与真实加载

- **test_rendering.py**：10/12/14/16 px 等宽网格（`a` 500、`中`/`，` 1000、`─`/`╳` 500、`a中b` 2000 单位）全部通过。
- **test_browser_load.py**：Edge 无头模式加载三个字重，无 OTS/字体解码错误；16 px 下 `latin10 = cjk5 = box10 = 80 px`，`mixed = 32 px`。
- **test_windows_gdi.ps1**：GDI+ 私有字体集合加载 Regular/Bold；18 px 下 10 拉丁 = 5 汉字 = 90.0 px；样张框线、粗体与中文注释显示正常。
- **test_windows_terminal.ps1**：Windows Terminal 1.25 真实安装实测通过——临时安装 Regular/Bold 到当前用户、写入独立 WT 片段并启动测试窗口，16 px 下中文/拉丁/框线/粗体与制表符渲染正常；脚本已自动关闭窗口并清理临时字体、注册表值与 WT 片段（未改动现有 `settings.json`）。
- **tests/preview.png**：三个字重的 26 px 代码/混排/单双框线预览，由 `python tests/test_rendering.py --preview` 自动重建。

## 7. FontBakery universal

- 已修复并通过的关键项：
  - `integer_ppem_if_hinted`（`head.flags` bit 3）
  - `nested_components`（544 个嵌套复合字形已展开）
  - `no_mac_entries`（移除 Mac platform 1 记录）
  - `valid_glyphnames`（`post` 3.0）
  - `ttx_roundtrip`（清除 GSUB FeatureParams 对 256+ nameID 的引用）
  - `base_has_width`（U+1CEB3 由 0 改为 500）
  - `opentype/fsselection`（Medium 设置 REGULAR 位，`usWeightClass` 仍为 500）
- 剩余唯一 FAIL：`file_size`（字体 15.5–16.4 MB > FontBakery 默认 9 MB 阈值）。`build/check_fontbakery.py` 与 CI 中显式排除并在本文记录；脚本切到仓库根目录并传相对路径（`dist/...`）后用 `--jobs 1` 单进程运行，既避开 freetype-py 对中文绝对路径的打开失败，也避免大字体并行检查偶发崩溃。
- WARN 级建议（不影响质量门）：`gdef_*` 标记分类、`monospace` 离群字宽/度量条数、`cjk_chws_feature` 缺 `chws`/`vchw`、`contour_count`、`gpos_kerning_info` 无 kern、`math_signs_width`、`soft_hyphen`、`stylisticset_description`、`overlapping_path_segments`、`unreachable_glyphs`（Iosevka 的 6000+ 备用/变体字形未在 cmap 中使用，属基础字体固有内容）。

## 8. 已知问题与限制

1. **体积较大**：单字重 15.5–16.4 MB（CJK hinting + 8105 汉字 + Iosevka 全量备用字形）；发布 zip 约 17.2 MB。网络字体场景需按需子集化。
2. **字符覆盖范围**：仅 8105 个规范汉字；扩展 A/B 其它字、兼容汉字、半角假名（U+FF61–FF9F）、Nerd Fonts 图标未覆盖；Powerline 22/56（详见 `docs/missing-chars.md`）。
3. **无连字、无 Italic/可变字重**：`=>`、`!=`、`->` 不自动连字；当前仅 Regular/Medium/Bold 三个静态字重。
4. **行高必须 1.25 em**：VS Code 若设置 `lineHeight: 1.5`（如 16 px 字号配 24 px 行高），框线竖线会在行间出现空隙；设为 1.25 或 20 px 后连续（终端通常按字体度量 1.25 em 自动排布）。
5. **无 Mac platform 1 名称记录**：按 FontBakery 建议只保留 Windows Unicode 名称记录；极老旧的 macOS 软件可能需要额外回退。
6. **post 3.0 无字形名**：成品字体不保存 PostScript 字形名（`post` 表 3.0）；如需按字形名处理（如旧式工具），请在构建中间产物（`dist/cjk-*` / `dist/merged-*`）上操作或安装 FontBakery 前单独配置保留 `post` 2.0。
7. **系统级安装实测范围**：本次完成 GDI+ 私有加载、Edge OTS 加载与 Windows Terminal 1.25 临时安装实测（已清理）；未在真实 VS Code 窗口中重复安装测试，但浏览器/FreeType 与 GDI 路径均已覆盖。
8. **小字号 hinting 的取舍**：12 px 下细竖线（`│`）在 FreeType 灰阶中为 2 列 42% 灰度的抗锯齿表现，与 Iosevka 原版一致，整体观感正常；不同渲染器（GDI/DirectWrite/FreeType）可能有细微差异，建议在目标终端确认。
