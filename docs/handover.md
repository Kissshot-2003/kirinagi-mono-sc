# 雾栀字体项目交接文档

> 更新：2026-12-16
> 仓库：`C:\通用工程\雾栀字体`
> 许可证：SIL Open Font License 1.1

## 1. 项目概况

雾栀等宽（英文名 Kirinagi Mono SC）是一款面向中文编程场景的开源免费等宽字体：拉丁字母、数字与符号使用 Iosevka 的等宽骨架，汉字使用未来荧黑的双宽字形，目标是「科技感、未来感」且保持终端可读性。英文名演变：`Wuzhi Mono SC`（因第 9 类存在 `WUZHI` 在先商标）→ `Nebrigo Mono SC`（发现已被使用）→ `Kirinagi Mono SC`（2026-12-16 定名，取自日语 霧 kiri + 凪 nagi）。

- 英文家族名：`Kirinagi Mono SC`
- 中文家族名：`雾栀等宽`
- PostScript：`KirinagiMonoSC-Regular` / `KirinagiMonoSC-Bold`

## 2. 当前状态

| 项目 | 状态 |
|---|---|
| 字重 | Regular、Bold |
| 汉字覆盖 | 8105（《通用规范汉字表》全部一、二、三级字） |
| 码位总数 | 16,027 |
| 字形数 | 57,433（Regular）/ 57,427（Bold） |
| 单字重体积 | 约 12.6 MB |
| 发布包 | `dist\release\KirinagiMonoSC-0.1.0.zip`（9.1 MB） |
| 网格 | UPM 1000；拉丁 500；汉字与全角标点 1000 |
| 行框 | hhea / OS/2 均为 1000 / -250 / 0 |
| 版本 | 0.1.0（尚未公开发布） |
| 仓库状态 | 工作区干净，所有改动已提交 |

## 3. 环境依赖

| 组件 | 版本（开发机） | 用途 |
|---|---|---|
| Python | 3.14.8 | 全部构建脚本 |
| fontTools | 4.63.0 | 字体读写、子集、合并 |
| otf2ttf | 0.2 | CFF → TrueType 轮廓 |
| uharfbuzz | 0.57.0 | 整形测试 |
| Pillow | 12.2.0 | 相似度审核、字重测量 |
| Git | 2.55 | 版本管理 |
| PowerShell | Windows 自带 | 一键构建脚本 |

依赖清单见 `requirements.txt`。

## 4. 快速开始

```powershell
cd C:\通用工程\雾栀字体
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 一键构建（Regular + Bold）
.\build\build.ps1

# 整形测试
python tests\test_shaping.py

# 浏览器加载与网格测试（需先 pip install -r requirements-dev.txt）
python tests\test_browser_load.py

# 相似度与来源审核
python build\audit_similarity.py
```

基础字体体积大、不入库，需要先按 `sources/README.md` 下载并放到指定目录。

## 5. 目录结构

```
雾栀字体/
├── build/              # 构建与审核脚本
│   ├── build.ps1       # 一键流水线
│   ├── subset_font.py  # 字符集裁剪
│   ├── scale_glyphs.py # 长宽比缩放（不改步进）
│   ├── geometrize.py   # 曲线折线化、网格吸附、方向吸附
│   ├── stylize.py      # 切角试验（当前流水线未使用）
│   ├── merge_fonts.py  # 拉丁 + 汉字合并
│   ├── rename_font.py  # 家族名、字重、版权、中文本地化名
│   ├── fix_metrics.py  # 垂直度量统一
│   ├── align_boxdrawing.py # 框线/方块对齐行框
│   ├── clean_glyf_flags.py # 清理不合规的 OVERLAP_SIMPLE 标志
│   ├── validate.py     # 结构、网格、框线、保留名、字形标志校验
│   ├── make_specimen.py# 浏览器样张
│   ├── package_release.py # 发布包
│   └── audit_similarity.py # 与本地字体的相似度对比
├── config/
│   ├── names.json      # 家族名、版本、版权、厂商 ID
│   └── metrics.json    # UPM、步进、行框、cap/x-height
├── data/
│   ├── general-standard-8105.txt # 正式字符集
│   ├── common-3500.txt           # 早期字符集（当前构建未使用）
│   └── test-chars.txt            # 标点与测试文本
├── docs/               # 设计纲要、路线图、审核、本文档
├── sources/            # 基础字体（不入库）
│   ├── latin/          # Iosevka 34.9.2
│   ├── cjk-glow/       # 未来荧黑 0.93（当前使用）
│   └── cjk/            # 思源黑体 2.005R（备选）
├── tests/              # 整形测试、样张与对比页
├── dist/               # 构建产物与发布包（不入库）
├── AUTHORS.md
├── LICENSE
└── README.md
```

## 6. 构建流水线

`build/build.ps1` 对 `Regular`、`Bold` 各跑一遍：

1. **裁剪** `subset_font.py`
   以 8105 字 + 测试字符 + 标点区为字符集；排除 Iosevka 已有的码位；丢弃汉字源的 `GSUB/GPOS/GDEF/BASE/vhea/vmtx`。
2. **轮廓转换** `otf2ttf`
   未来荧黑是 CFF 轮廓，Iosevka 是 TrueType，合并前必须统一。
3. **长宽比** `scale_glyphs.py`
   仅缩放汉字墨迹：`--scale-x 1.03 --scale-y 0.97 --cjk-only`，步进保持 1000。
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
    UPM、步进、框线、字形标志、保留字体名。
11. **样张** `make_specimen.py`
12. **打包** `package_release.py`

## 7. 已确定的设计决策

| 决策 | 值 | 依据 |
|---|---|---|
| 拉丁骨架 | Iosevka 34.9.2 Regular/Bold | 参数化、OFL、步进 500 |
| 汉字骨架 | 未来荧黑 SC Normal 0.93 Book/Bold | Book 竖笔 80/78，最接近 Iosevka 的 78 |
| 汉字长宽比 | x1.03 / y0.97 | 竖笔变为 79/78，仍与拉丁匹配 |
| 几何化 | tolerance 8 | 保留未来荧黑的几何曲线 |
| 网格 | 拉丁 500 / 汉字 1000 | 终端双宽对齐的硬约束 |
| 行框 | 1000 / -250 / 0 | 总高 1.25 em |
| 框线 | 平移 +35 对齐行框 | TUI 不断线 |

决策过程与数据见 `docs/design-brief.md`，相似度审核见 `docs/audit-0.1.0.md`。

## 8. 测试与质量门

| 工具 | 检查内容 |
|---|---|
| `build/validate.py` | UPM 1000、ASCII 500、汉字/全角 1000、半角 500、框线覆盖行框、OVERLAP_SIMPLE 标志、保留字体名 |
| `tests/test_shaping.py` | HarfBuzz 实际整形：网格、混排、框线、8105 汉字逐一 1000 |
| `tests/test_browser_load.py` | Playwright + Edge：FontFace 加载、无 OTS 报错、16px 下网格等宽（需 `pip install -r requirements-dev.txt`） |
| `tests/test_windows_gdi.ps1` | Windows GDI+ 私有加载：不安装系统，渲染样张并测量 10 拉丁 = 5 汉字 |
| VS Code 1.126.0 真实安装（手工） | 临时安装到当前用户字体目录 → 隔离配置启动 → 编辑器字体计算值为 `Kirinagi Mono SC` 16px → 截图确认代码、中文、对齐标尺与框线；测试后已卸载清理 |
| `build/audit_similarity.py` | 与 Sarasa、微软雅黑、SimHei、等线、SimSun、Consolas 的 IoU，以及 name 表来源污染 |
| 浏览器加载（手工） | 本地 HTTP 服务 + Edge/Playwright：`FontFace.load()` 两个字重均应成功，`document.fonts` 状态为 loaded |

当前两个字重均通过。

浏览器验证小提示：无头浏览器直接打开 `file://` 无法加载本地字体（安全策略），需要先起一个本地 HTTP 服务，例如在项目根目录执行 `python -m http.server 8765 --bind 127.0.0.1`，再访问 `http://127.0.0.1:8765/tests/specimen.html`。

## 9. 许可证与合规

- 字体整体以 OFL 1.1 发布，全文见 `LICENSE`。
- 拉丁来自 Iosevka：Copyright 2015-2026, Renzhi Li（Belleve Invis）。
- 汉字来自未来荧黑：Copyright (c) 2020, Celestial Phineas；(c) 2021 Project Welai。
- 未来荧黑上游为思源黑体（Adobe），设计者致谢见 `AUTHORS.md`。
- 衍生字体已改名，主名称未使用任何保留字体名。
- 基础字体二进制不入库；发布包内附 `OFL.txt` 与 `CREDITS.md`。
- **正式商用前请做商标检索并咨询知识产权律师**，见第 10 节。

## 10. 已知限制

- 仍是衍生设计：汉字骨架来自未来荧黑（再上游思源黑体），不是原创骨架。
- 覆盖仅 8105 字：扩展 A/B 生僻字、半角假名、竖排标点、兼容汉字尚未覆盖。
- 汉字源的 OpenType 布局特性被丢弃（`GSUB/GPOS`），目前只有 Latin 侧特性。
- 未做 CJK hinting；小字号清晰度依赖渲染器。
- 只有 Regular/Bold，无 Italic、Medium、可变字重。
- 不含编程连字：当前预编译 Iosevka 不把 `=>`、`!=`、`->` 等替换为连字（GSUB 的 `calt` 是语境变体，不是连字）；如需要需自行补 glyph 与 GSUB 规则。
- 0.1.0 只在本地打包，尚未发布到 GitHub / Google Fonts。
- 英文名最终定为 `Kirinagi`（曾用 `Wuzhi`、`Nebrigo`，见 `docs/audit-0.1.0.md` 第 8 节）。`Wuzhi` 在第 9 类存在在先商标 `WUZHI`；`Nebrigo` 曾被用户发现已被使用；`KIRINAGI` 的 CNIPA 第 9/16/42 类检索尚未完成。
- VS Code 实测中编辑器行高设为 24px（16px 字号的 1.5 倍）时框线竖线会出现间隙；设为 20px（1.25 倍，与行框一致）后框线连续。终端类应用通常按字体度量 1.25em 排布，不受影响。

## 11. 下一步候选

1. 骨架规则化试验已评估，**不采用**网格吸附与方向吸附（见 `docs/design-brief.md`）；若继续提升原创性，转向手工设计：挑高频字重画骨架。
2. 补 Medium / Italic 或可变字重。
3. 扩大覆盖（扩展 A/B、半角假名、竖排标点）。
4. 建 GitHub 仓库与 0.1.0 Release。
5. 做 `KIRINAGI` 在 CNIPA 第 9/16/42 类的商标检索。
6. 在真实 Windows Terminal / VS Code 中安装测试。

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

## 13. Git 历史节点

| 提交 | 内容 |
|---|---|
| `9046419` | 项目骨架、规范与首个合并字体 |
| `a4ffe86` | 补齐 Bold 字重 |
| `5ba74c1` | 字符覆盖扩展到 8105 字 |
| `b7ee805` | 框线对齐终端行框 |
| `1fc1f8b` | HarfBuzz 整形测试 |
| `91f4153` | 原创性与合规审核 |
| `d3d74d8` | 正式流程改用几何化造型 |
| `94c1eff` | 切换到未来荧黑基底 |
| `4d001c6` | 方向吸附与 20 字骨架规则化试验 |

## 14. 交接清单

- [ ] 打开 `tests\specimen.html` 与各 `*-compare.html`，确认观感
- [x] VS Code 真实安装实测（已清理）；Windows Terminal 尚未实测
- [x] 决定骨架规则化是否采用网格 20：已评估，不采用
- [x] `雾栀` / `Wuzhi` CNIPA 检索（2026-12-16 已操作）；英文名已改为 `Kirinagi`，`KIRINAGI` 待检索
- [ ] 决定发布渠道与版本号
- [ ] 阅读 `docs/design-brief.md` 与 `docs/audit-0.1.0.md`
