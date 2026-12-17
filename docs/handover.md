# 雾栀等宽新黑（Kirinagi Mono SC）交接文档

> 更新：2026-12-17
> 仓库：`C:\通用工程\雾栀字体`
> 许可证：SIL Open Font License 1.1

## 1. 项目概况

雾栀等宽新黑是一款面向中文编程场景的开源免费等宽字体：拉丁字母、数字与符号使用 Iosevka 的等宽骨架，汉字使用未来荧黑 Glow Sans SC 的双宽字形，目标是「科技感、未来感」且保持终端可读性。

- 英文家族名：`Kirinagi Mono SC`
- 中文家族名：`雾栀等宽新黑`
- 风格描述：等宽新黑体（monospaced neo-grotesque sans-serif），写入 nameID 10 与 README/发行页
- PostScript：`KirinagiMonoSC-Regular` / `KirinagiMonoSC-Medium` / `KirinagiMonoSC-Bold`
- 文件名：`KirinagiMonoSC-Regular.ttf` / `KirinagiMonoSC-Medium.ttf` / `KirinagiMonoSC-Bold.ttf`
- 厂商 ID：`KRNG`
- 词源：**Kirinagi** = 日语 霧（kiri，雾）+ 凪（nagi，风平浪静），自造复合词

英文名演变：

1. `Wuzhi Mono SC`：CNIPA 第 9 类存在 `WUZHI` 在先商标，弃用
2. `Nebrigo Mono SC`：自造词，CNIPA 第 9/16/42 类无结果，但用户发现在必应已被使用，弃用
3. `Kirinagi Mono SC`：最终名称

> `KIRINAGI` 的 CNIPA 第 9/16/42 类检索已于 2026-12-17 完成，用户反馈无问题（官方数据有滞后，正式商用前建议代理机构复核）。

## 2. 当前状态

| 项目 | 状态 |
|---|---|
| 版本 | 0.1.0（已发布 GitHub Release） |
| 字重 | Regular、Medium、Bold |
| 汉字覆盖 | 8105（《通用规范汉字表》全部一、二、三级字） |
| 码位总数 | 16,027 |
| 字形数 | 57,433（Regular / Medium）/ 57,427（Bold） |
| 单字重体积 | 约 12.6 MB |
| 发布包 | `dist\release\KirinagiMonoSC-0.1.0.zip`（13.6 MB） |
| 网格 | UPM 1000；拉丁 500；汉字与全角标点 1000 |
| 行框 | hhea / OS/2 均为 1000 / -250 / 0 |
| 仓库状态 | 工作区干净（最新提交见 `git log -1`） |

## 3. 环境依赖

| 组件 | 版本（开发机） | 用途 |
|---|---|---|
| Python | 3.14.8 | 全部构建脚本 |
| fontTools | 4.63.0 | 字体读写、子集、合并 |
| otf2ttf | 0.2 | CFF → TrueType 轮廓 |
| uharfbuzz | 0.57.0 | 整形测试 |
| Pillow | 12.2.0 | 相似度审核、字重测量 |
| Playwright | 1.66.0 | 浏览器加载回归测试（仅开发） |
| Git | 2.55 | 版本管理 |
| PowerShell | Windows 自带 | 一键构建脚本 |

安装：

```powershell
pip install -r requirements.txt        # 构建依赖
pip install -r requirements-dev.txt    # 浏览器测试依赖（可选）
```

## 4. 快速开始

```powershell
cd C:\通用工程\雾栀字体
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 一键构建（Regular + Medium + Bold）+ 校验 + 样张 + 打包
.\build\build.ps1

# 质量门
python build\validate.py dist\KirinagiMonoSC-Regular.ttf
python tests\test_shaping.py
python tests\test_browser_load.py
python build\audit_similarity.py
pwsh -NoProfile -File tests\test_windows_gdi.ps1
```

基础字体体积大、不入库，需要先按 `sources/README.md` 下载并放到指定目录。

## 5. 目录结构

```
雾栀字体/
├── build/
│   ├── build.ps1          # 一键流水线
│   ├── common.py          # 路径与配置读取
│   ├── subset_font.py     # 字符集裁剪
│   ├── scale_glyphs.py    # 长宽比缩放（同步 hmtx lsb）
│   ├── geometrize.py      # 曲线折线化、网格吸附、方向吸附
│   ├── stylize.py         # 早期切角试验（正式流程未使用）
│   ├── merge_fonts.py     # 拉丁 + 汉字合并
│   ├── rename_font.py     # 家族名、字重、版权、中文本地化名
│   ├── fix_metrics.py     # 垂直度量统一
│   ├── align_boxdrawing.py# 框线/方块对齐行框
│   ├── clean_glyf_flags.py# 清理不合规 OVERLAP_SIMPLE 标志
│   ├── validate.py        # 结构、网格、框线、lsb、标志、命名校验
│   ├── make_specimen.py   # 浏览器样张
│   ├── package_release.py # 发布包
│   ├── audit_similarity.py# 与本地字体的相似度对比
│   └── radical_trial.py   # 高频偏旁切角试验
├── config/
│   ├── names.json         # 家族名、版本、版权、厂商 ID
│   └── metrics.json       # UPM、步进、行框、cap/x-height
├── data/
│   ├── general-standard-8105.txt # 正式字符集
│   ├── common-3500.txt           # 早期字符集（当前未使用）
│   └── test-chars.txt            # 标点与测试文本
├── docs/                  # 设计纲要、路线图、审核、交接
├── sources/               # 基础字体（不入库）
├── tests/                 # 测试脚本、样张与对比页
├── dist/                  # 构建产物与发布包（不入库）
├── AUTHORS.md / LICENSE / README.md
```

## 6. 构建流水线

`build/build.ps1` 对 `Regular`、`Medium`、`Bold` 各跑一遍：

1. **裁剪** `subset_font.py`
   字符集 = 8105 字 + `data/test-chars.txt` + 标点区 `0x3000-0x303F,0xFF01-0xFF60`；排除 Iosevka 已有码位；丢弃汉字源的 `GSUB/GPOS/GDEF/BASE/vhea/vmtx`。
2. **轮廓转换** `otf2ttf`
   未来荧黑是 CFF 轮廓，Iosevka 是 TrueType，合并前必须统一。
3. **长宽比** `scale_glyphs.py`
   仅缩放汉字墨迹：`--scale-x 1.03 --scale-y 0.834 --center-y 318 --cjk-only`，步进保持 1000；**同步把 hmtx 的 lsb 更新为新的 xMin**。
4. **几何化** `geometrize.py`
   `--tolerance 8`：按最大偏差把曲线折线化。
5. **合并** `merge_fonts.py`
   `fontTools.merge.Merger`，拉丁在前（重复码位时拉丁优先），丢弃 `vhea/vmtx`。
6. **改名** `rename_font.py`
   写入家族名、子家族名、PostScript 名、中文本地化名、版权声明、`usWeightClass`、`fsSelection`、`macStyle`。
7. **度量统一** `fix_metrics.py`
   hhea / OS/2 统一为 1000 / -250 / 0，写入 capHeight 735、xHeight 520。
8. **框线对齐** `align_boxdrawing.py`
   U+2500–259F 整体平移 +35，使竖线覆盖行框。
9. **清理字形标志** `clean_glyf_flags.py`
   只在每个简单字形的第一个点上保留 `OVERLAP_SIMPLE`，避免浏览器 OTS 校验拒绝。
10. **校验** `validate.py`
    UPM、步进、框线、汉字 lsb == xMin、OVERLAP_SIMPLE、保留字体名。
11. **样张** `make_specimen.py`
12. **打包** `package_release.py`

## 7. 已确定的设计决策与数据

| 决策 | 值 | 依据 |
|---|---|---|
| 拉丁骨架 | Iosevka 34.9.2 Regular / Medium / Bold | 参数化、OFL、步进 500 |
| 汉字骨架 | 未来荧黑 Glow Sans SC Normal 0.93 Book / Medium / Bold | Book 竖笔 80/78，最接近 Iosevka 的 78；Medium 与 Iosevka Medium 配对后墨迹/字比 0.46（Regular 0.47、Bold 0.49） |
| 汉字长宽比 | x1.03 / y0.834（center-y 318） | 更扁、更舒展的扁方比例，宽高比约 1.21–1.24；垂直中心保持在约 376 |
| 常用字居中 | 修复 hmtx lsb 后 x 中心均值 510.9 → 497.5 | 中 499.5，国 500，永 499 |
| 几何化 | tolerance 8 | 保留未来荧黑的几何曲线 |
| 网格 | 拉丁 500 / 汉字 1000 | 终端双宽对齐的硬约束 |
| 行框 | 1000 / -250 / 0 | 总高 1.25 em |
| 框线 | 平移 +35 对齐行框 | TUI 不断线 |
| 骨架网格规则化 | 不采用 | 24/48/96px 下差异很小，部分网格形变达 4.5% |
| 偏旁切角试验 | 暂不并入 | 10 偏旁 × 100 字，IoU 0.820 → 0.810，降幅有限 |

相似度（Regular，汉字样字 / 拉丁样字 IoU）：

| 对比字体 | 汉字 | 拉丁 |
|---|---:|---:|
| Sarasa Mono SC | 0.833 | 1.000 |
| 微软雅黑 | 0.730 | 0.676 |
| 黑体 SimHei | 0.732 | 0.621 |
| 等线 DengXian | 0.628 | 0.530 |
| 宋体 SimSun | 0.462 | 0.522 |
| Consolas | 0.264 | 0.732 |

- 8105 个通用规范汉字中轮廓完全相同的字形组数：**0**
- 详细过程见 `docs/design-brief.md`、`docs/audit-0.1.0.md`

## 8. 测试与质量门

| 工具 | 检查内容 |
|---|---|
| `build/validate.py` | UPM 1000、ASCII 500、汉字/全角 1000、半角 500、框线覆盖行框、汉字 hmtx lsb == xMin、OVERLAP_SIMPLE 标志、保留字体名 |
| `tests/test_shaping.py` | HarfBuzz 实际整形（Regular/Medium/Bold）：网格、混排、框线、8105 汉字逐一 1000 |
| `tests/test_browser_load.py` | Playwright + Edge（Regular/Medium/Bold）：FontFace 加载、无 OTS 报错、16px 下网格等宽（需 `pip install -r requirements-dev.txt`） |
| `tests/test_windows_gdi.ps1` | Windows GDI+ 私有加载：不安装系统，渲染样张并测量 10 拉丁 = 5 汉字 |
| `tests/test_windows_terminal.ps1` | Windows Terminal 1.25 真实安装：临时安装字体 + 独立 WT 片段（不改 `settings.json`）→ 16px 渲染截图 → 自动清理；实测拉丁/汉字/框线列对齐、Bold 字重、彩色与制表符正常 |
| `build/audit_similarity.py` | 与 Sarasa、微软雅黑、SimHei、等线、SimSun、Consolas 的 IoU，以及 name 表来源污染 |
| VS Code 1.126.0 真实安装（手工） | 临时安装到当前用户字体目录 → 隔离配置启动 → 编辑器字体计算值为 `Kirinagi Mono SC` 16px → 截图确认渲染；测试后已卸载清理 |

当前三个字重均通过。

提示：无头浏览器直接打开 `file://` 无法加载本地字体，需要先在项目根目录启动本地 HTTP 服务：

```powershell
python -m http.server 8765 --bind 127.0.0.1
# 访问 http://127.0.0.1:8765/tests/specimen.html
```

## 9. 许可证、商标与合规

- 字体整体以 OFL 1.1 发布，全文见 `LICENSE`；`LICENSE` 顶部列出本项目、Iosevka、Glow Sans 与上游思源黑体的版权声明，并声明保留字体名 `Kirinagi` 与 `雾栀`（OFL 1.1 条款 3）。
- 拉丁来自 Iosevka：Copyright 2015-2026, Renzhi Li（Belleve Invis），OFL 未声明保留字体名。
- 汉字来自未来荧黑：Copyright (c) 2020, Celestial Phineas；(c) 2021 Project Welai，OFL 未声明保留字体名。
- 未来荧黑上游为思源黑体（Copyright 2014-2025 Adobe，with Reserved Font Name `Source`），设计者致谢见 `AUTHORS.md`；本项目主字体名未使用 `Source`。
- 衍生字体已改名，主名称未使用任何上游保留字体名；本项目自行声明保留名 `Kirinagi` / `雾栀`。
- 基础字体二进制不入库；发布包内附 `OFL.txt` 与 `CREDITS.md`。
- 法律风险复核（2026-12-17）见 `docs/audit-0.1.0.md` 第 11 节：已补齐 LICENSE 版权声明与 RFN 声明；用户已完成 `KIRINAGI` 第 9/16/42 类 CNIPA 检索（反馈无问题）；nameID 257–275 的其他字体样式名已清除。

CNIPA 检索记录（2026-12-16，用户登录后操作）：

- 中文「雾栀」：7 条含「雾栀」的商标，无完全相同的「雾栀」；有效商标为「云雾栀栀」（菓子熟了（南京）食品有限公司，第 43/35/32/30 类，专用权至 2034-01-27），不在第 9/16/42 类。
- 英文 `WUZHI`：第 9 类已有相同在先商标（申请号 47062897，青岛无治智能科技有限公司）→ 弃用旧名。
- `NEBRIGO`：第 9/16/42 类检索无结果，但用户发现已被使用 → 弃用。
- `KIRINAGI`：2026-12-17 用户登录 CNIPA 完成第 9/16/42 类检索，反馈无问题；官方数据有滞后，正式商用前建议由代理机构复核。
- 官方数据有滞后，近似判断属专业审查；正式商用前建议由代理机构做正式检索并咨询律师。

## 10. 已知限制

- 仍是衍生设计：汉字骨架来自未来荧黑（再上游为思源黑体），并非原创骨架。
- 覆盖仅 8105 字：扩展 A/B、半角假名、竖排标点、兼容汉字等尚未覆盖。
- 汉字源的 OpenType 布局特性被丢弃（`GSUB/GPOS`），目前只有 Latin 侧特性。
- 不含编程连字：当前预编译 Iosevka 不把 `=>`、`!=`、`->` 等替换为连字。
- 未做 CJK hinting；小字号清晰度依赖渲染器。
- 只有 Regular / Medium / Bold，无 Italic 或可变字重。
- 0.1.0 已发布到 GitHub Releases（`https://github.com/Kissshot-2003/kirinagi-mono-sc/releases/tag/v0.1.0`）；尚未发布到 Google Fonts。
- VS Code 实测中编辑器行高设为 24px（16px 字号的 1.5 倍）时框线竖线会出现间隙；设为 20px（1.25 倍，与行框一致）后框线连续。终端类应用通常按字体度量 1.25em 排布，不受影响。
- Windows Terminal 1.25.3131.0 实测通过：16px 下 10 拉丁 = 5 汉字列对齐，Bold、彩色、框线、制表符正常；样张截图见 `C:\Users\karl2\AppData\Local\Temp\opencode\kirinagi-wt-sample.png`。测试脚本已自动清理临时安装与片段。

## 11. 下一步候选

1. 决定是否申请注册「雾栀」「Kirinagi」商标（建议至少覆盖第 9/16/42 类），并复查中文「雾栀」商标。
2. 考虑发布到 Google Fonts 等其它渠道（可选）。
3. 若需更强原创性：将偏旁切角试验扩展为整套左偏旁笔形重设计，或手工重画高频字骨架。
4. 补 Italic 或可变字重（Medium 已完成）。
5. 编程连字（如需要自行补 glyph 与 GSUB 规则）。
6. 扩大覆盖（扩展 A/B、半角假名、竖排标点）。
7. 小字号 hinting 与灰度测试。
8. 汉简隶书方向：推进「雾栀等宽新隶」试验（见 `docs/hanslip-trial.md`），补全 8,105 字、自研隶书笔形与多字重。

## 12. 踩过的坑

- **PowerShell 变量名不区分大小写**：函数参数 `$Name` 会覆盖循环变量 `$name`，导致中文标签被写进 PostScript 名。已改为 `$Label`。
- **fontTools 合并竖排表失败**：`vhea/vmtx` 两边不一致时断言失败，合并时丢弃。
- **GSUB 偏移溢出**：同时合并两套布局表会超出 16 位偏移；现在丢弃汉字源的布局表，并排除重复码位。
- **轮廓格式必须一致**：CFF 与 TrueType 不能直接合并，先用 `otf2ttf`。
- **Mac 平台名称记录**：旧记录含非 Mac Roman 字符会导致保存失败；`rename_font.py` 会丢弃旧 Mac 记录后重建核心英文名。
- **控制台乱码**：PowerShell 的 GBK 控制台显示中文脚本输出会乱码，只是显示问题，文件内容是 UTF-8。
- **GitHub 大文件下载慢**：用 `curl -C -` 断点续传，未来荧黑 64 MB 下载耗时较长。
- **浏览器 OTS 拒绝字体**：合并后的 glyf 在多个点带上 `OVERLAP_SIMPLE`（bit 6），Chromium 报 `Bad glyph flag (101), bit 6 must be set to zero` 并拒绝加载。`clean_glyf_flags.py` 只在每个字形第一个点保留该位；`validate.py` 也加了对应检查。
- **框线样张错位**：`make_specimen.py` 的框线示例列宽写错，且 `line-height: 1.2` 小于行框 1.25 导致竖线断开。已修正为 21 格对齐模板、`line-height: 1.25`，并加了 `check_box_lines()` 自动检查。
- **样张 Bold 404**：Windows 路径 `str(Path)` 生成反斜杠，写进 CSS `url()` 会被转义。改用 `Path.as_posix()`。
- **汉字整体右移 12 单位**：`scale_glyphs.py` 变换轮廓后未更新 `hmtx` 的 lsb，导致后续折线化读取时被二次偏移。已同步 `hmtx` 的 lsb，并在 `validate.py` 检查所有汉字 lsb == xMin。
- **对比页空白**：用 PowerShell 双引号 here-string 写 Python 脚本时，`$faces` 等被 PowerShell 提前展开导致 HTML 为空。已用独立脚本重新生成对比页。
- **GDI+ 测试输出路径非法**：`System.Drawing.Bitmap.Save` 在目录不存在时抛 “A generic error occurred in GDI+”，属于输出路径问题，不是字体问题。
- **Windows Terminal 片段不生效**：运行中的 WT 只在设置重载时重新读取 `Fragments`；写入片段后需触碰 `settings.json` 的修改时间（不改内容）等待约 2.5 秒再启动，且 `wt --profile` 含空格的配置名要整体加引号。
- **Windows PowerShell 5.1 读取无 BOM 的 UTF-8 脚本**：会把中文按 GBK 解析导致样张乱码和引号错乱；`test_windows_terminal.ps1` 生成的临时样张脚本改用 `utf8BOM` 写入。
- **name 表残留基础字体身份字段**：`rename_font.py` 早期只重写了 1/2/3/4/5/6/16/17，Iosevka 的 nameID 8/9（厂商/设计者）、10（描述）、21/22（WWS Family/Subfamily = Iosevka Regular）仍留在成品里。现已统一重写 8/9/10 并移除 21/22，`validate.py` 把检查范围扩大到所有身份与描述字段（nameID 10/21/22），并校验中文描述含「等宽新黑体」。
- **name 表残留其他字体样式名**：Iosevka 的 nameID 257–275（`ssXX` 样式名）引用了 Andale Mono、Consolas、IBM Plex Mono、JetBrains Mono 等字体名；2026-12-17 已全部清除，GSUB `ss01`–`ss20` 特性保留，`validate.py` 新增 nameID ≥ 256 检查。

## 13. Git 历史节点

| 提交 | 内容 |
|---|---|
| `9046419` | 项目骨架、规范与首个合并字体 |
| `a4ffe86` | 补齐 Bold 字重 |
| `5ba74c1` | 字符覆盖扩展到 8105 字 |
| `b7ee805` | 框线对齐终端行框 |
| `1fc1f8b` | HarfBuzz 整形测试 |
| `91f4153` | 原创性与合规审核 |
| `73a20b6` | 发布打包脚本与 0.1.0 发布包 |
| `ac3ae2a` | 修复浏览器 OTS 校验失败（OVERLAP_SIMPLE）与样张问题 |
| `2b782aa` | 浏览器加载回归测试、名称检查记录 |
| `064d605` | 骨架规则化评估结论：不采用；修复对比页 |
| `0ec5434` | Windows GDI+ 私有加载验证 |
| `2eb1fcc` | VS Code 真实安装测试 |
| `5af9ba7` | 发布前审核与文档修正 |
| `94c1eff` | 切换到未来荧黑基底 |
| `718b2cc` | 英文名更改为 Nebrigo |
| `edbccc4` | 修正汉字整体右偏（hmtx lsb） |
| `8b90a72` | 查重复核 |
| `cb43bc0` | 高频偏旁切角试验 |
| `1a4a45a` | 英文名最终切换为 Kirinagi Mono SC |

## 14. 交接清单

- [ ] 打开 `tests\specimen.html` 与 `tests\radical-compare.html`，确认观感
- [x] VS Code 真实安装实测（已清理）；Windows Terminal 1.25 真实安装实测通过（`tests\test_windows_terminal.ps1`，已清理）
- [x] 决定骨架规则化是否采用网格 20：已评估，不采用
- [x] `雾栀` / `Wuzhi` CNIPA 检索（2026-12-16 已操作）
- [x] 英文名最终定为 `Kirinagi`；`NEBRIGO` 已弃用
- [x] 做 `KIRINAGI` CNIPA 第 9/16/42 类检索（2026-12-17 完成，无问题）
- [ ] 决定发布渠道与版本号
- [ ] 阅读 `docs/design-brief.md` 与 `docs/audit-0.1.0.md`

## 15. 常用文件与命令

- 设计规范与试验记录：`docs/design-brief.md`
- 合规与查重记录：`docs/audit-0.1.0.md`
- 路线图：`docs/roadmap.md`
- 基础字体下载：`sources/README.md`
- 样张与对比页：`tests/README.md`
- 当前产物：`dist\KirinagiMonoSC-Regular.ttf`、`dist\KirinagiMonoSC-Medium.ttf`、`dist\KirinagiMonoSC-Bold.ttf`
- 当前发布包：`dist\release\KirinagiMonoSC-0.1.0.zip`
- 汉简隶书方向试验：`docs\hanslip-trial.md`（试验字体 `dist\trial\KirinagiXinli-Trial-Regular.ttf`，样张 `docs\promo\xinli-trial.png`）
