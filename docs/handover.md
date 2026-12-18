# 雾栀等宽新黑（Kirinagi Mono SC）交接文档

> 更新：2026-12-18（0.2.0）
> 本地仓库：`C:\通用工程\雾栀字体`
> 远端：`https://github.com/Kissshot-2003/kirinagi-mono-sc`
> 许可证：SIL Open Font License 1.1

## 1. 项目概况

雾栀等宽新黑是一款面向中文编程场景的开源免费等宽字体：拉丁字母、数字与符号使用 Iosevka 的等宽骨架，汉字使用未来荧黑 Glow Sans SC 的双宽字形，目标是「等宽新黑体 / 科技感、未来感」并保持终端可读性。

- 英文家族名：`Kirinagi Mono SC`
- 中文家族名：`雾栀等宽新黑`
- 风格描述：等宽新黑体（monospaced neo-grotesque sans-serif），写入 nameID 10
- PostScript：`KirinagiMonoSC-Regular` / `KirinagiMonoSC-Medium` / `KirinagiMonoSC-Bold`
- 文件名：`KirinagiMonoSC-Regular.ttf` / `Medium.ttf` / `Bold.ttf`
- 厂商 ID：`KRNG`
- 词源：**Kirinagi** = 日语 霧（kiri，雾）+ 凪（nagi，风平浪静），自造复合词

英文名演变：`Wuzhi Mono SC`（CNIPA 第 9 类在先商标，弃用）→ `Nebrigo Mono SC`（检索无果但网络已被使用，弃用）→ **`Kirinagi Mono SC`**（2026-12-17 完成 CNIPA 第 9/16/42 类检索，用户反馈无问题；官方数据有滞后，正式商用前建议代理机构复核）。

## 2. 当前状态（0.2.0）

| 项目 | 状态 |
|---|---|
| 版本 | **0.2.0**（2026-12-18 构建完成；发布包 `dist/release/KirinagiMonoSC-0.2.0.zip`，约 17.2 MB） |
| 字重 | Regular / Medium / Bold |
| 汉字覆盖 | 8105（《通用规范汉字表》全部一、二、三级字） |
| 码位总数 | 16,027 |
| 字形数 | 57,433（Regular / Medium）/ 57,427（Bold） |
| 单字重体积 | 15.5–16.4 MB（含 CJK hinting） |
| 网格 | UPM 1000；拉丁 500；汉字与全角标点 1000；框线/方块 500 |
| 行框 | hhea / OS/2 均为 1000 / -250 / 0（1.25 em） |
| 汉字灰度 | 12–16 px 下 CJK/Latin 归一墨量比 0.96–1.02（优化前 1.03–1.15） |
| 汉字中心均值 | Regular `(499.86, 375.36)`、Medium `(499.60, 374.94)`、Bold `(499.65, 374.58)` |
| Hinting | ttfautohint `-a nnn -l 6 -r 50 -G 200 -n`；CJK 8068–8100/8105，框线 128/128 |
| 质量门 | validate / shaping / rendering / browser / GDI+ / Windows Terminal 1.25 / FontBakery（排除 file_size）全部通过 |

## 3. 环境依赖

| 组件 | 版本（开发机） | 用途 |
|---|---|---|
| Python | 3.14.8 | 全部构建脚本 |
| fontTools | 4.63.0 | 字体读写、子集、合并 |
| otf2ttf | 0.2 | CFF → TrueType 轮廓 |
| uharfbuzz | 0.57.0 | 整形测试 |
| Pillow | 12.2.0 | 相似度/灰度/渲染回归、预览图 |
| skia-pathops | 0.9.2 | 汉字轮廓内缩、弧线布尔运算 |
| ttfautohint-py | 0.6.1（ttfautohint 1.8.4.16） | 统一 TrueType hinting |
| Playwright | 1.66.0 | 浏览器加载回归测试（dev） |
| FontBakery | 1.1.0 | universal 质量门（dev） |
| Git / PowerShell | 2.55 / Windows 自带 | 版本管理与入口脚本 |

```powershell
pip install -r requirements.txt        # 构建依赖
pip install -r requirements-dev.txt    # 测试/FontBakery（可选）
```

## 4. 快速开始

```powershell
cd C:\通用工程\雾栀字体
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 新环境先下载基础字体（约 245 MB，只解压所需文件）
python build/fetch_sources.py

# 一键构建：Regular + Medium + Bold + 校验 + 样张 + 打包
python build\build.py
# 或兼容入口
.\build\build.ps1
python tests\test_shaping.py
python tests\test_rendering.py --preview
python tests\test_browser_load.py
python build\check_fontbakery.py
```

基础字体不入库，需要先按 `sources/README.md` 下载并放到 `sources/latin/`、`sources/cjk-glow/`。

## 5. 目录与构建脚本

```
雾栀字体/
├── build/
│   ├── build.py                 # 统一构建入口
│   ├── build.ps1                # 转发到 build.py 的 PowerShell 入口
│   ├── fetch_sources.py         # 下载/解压 Iosevka 与未来荧黑
│   ├── subset_font.py           # 裁剪汉字子集
│   ├── scale_glyphs.py          # 长宽比缩放（同步 hmtx lsb）
│   ├── adjust_cjk_weight.py     # 汉字轮廓等距内缩（灰度平衡）
│   ├── geometrize.py            # 曲线折线化（支持全离线点起始轮廓）
│   ├── center_cjk.py            # 汉字居中、超格缩放、溢出拉回
│   ├── merge_fonts.py           # 拉丁 + 汉字合并
│   ├── rename_font.py           # 命名/字重/版权/本地化；清 GSUB 名字引用；无 Mac 名称
│   ├── fix_metrics.py           # 垂直度量和关键度量
│   ├── flatten_nested.py        # 展开嵌套复合字形
│   ├── align_boxdrawing.py      # 旧框线整体平移 +35 对齐行框
│   ├── normalize_boxdrawing.py  # 重建 U+2500–257F（统一线宽/圆弧/对角线）
│   ├── polish_latin.py          # 小写 ×1.03、引号统一 y=434..793
│   ├── clean_glyf_flags.py      # 清理 OVERLAP_SIMPLE 标志
│   ├── hint_ttf.py              # ttfautohint 全字体 hinting
│   ├── finalize.py              # post 3.0、head bit 3、U+1CEB3 步进
│   ├── validate.py              # 结构/网格/框线/居中/引号/hinting 校验
│   ├── check_fontbakery.py      # FontBakery universal（排除 file_size）
│   ├── report_coverage.py       # 字符覆盖统计
│   ├── make_specimen.py         # 浏览器样张
│   ├── package_release.py       # 发布包
│   ├── audit_similarity.py      # 与本地字体相似度对比
│   ├── radical_trial.py / hanslip_trial.py / stylize.py  # 历史试验脚本
│   └── make_specimen.py / merge_fonts.py / ...
├── config/{names.json,metrics.json}
├── data/{general-standard-8105.txt,test-chars.txt,...}
├── docs/{design-brief,roadmap,handover,audit-0.1.0,missing-chars,hanslip-trial}.md
├── sources/{latin,cjk-glow,cjk,hanslip}   # 基础字体（不入库）
├── tests/{test_shaping.py,test_rendering.py,test_browser_load.py,test_windows_gdi.ps1,test_windows_terminal.ps1,*.html}
├── dist/                         # 构建产物与发布包（不入库）
├── .github/workflows/quality.yml # CI：下载源字体 → 构建 → 校验/FontBakery/渲染
├── README.md / CHANGELOG.md / TEST.md / AUTHORS.md / LICENSE
```

## 6. 构建流水线（`build/build.py`）

每个字重依次执行：

1. **裁剪** `subset_font.py`：8105 字 + test-chars + `0x3000–0x303F,0xFF01–0xFF60`，排除 Iosevka 已有码位，丢 `GSUB/GPOS/GDEF/BASE/vhea/vmtx`。
2. **CFF→TrueType** `otf2ttf`。
3. **长宽比** `scale_glyphs.py --scale-x 1.03 --scale-y 0.834 --center-y 318 --cjk-only`，步进保持 1000，同步 `hmtx lsb = xMin`。
4. **汉字灰度微调** `adjust_cjk_weight.py --erode d`（Regular 2.5 / Medium 2.0 / Bold 5.0；读 `config/metrics.json` 的 `cjkErode`）。
5. **几何化** `geometrize.py --tolerance 8`（已支持 `qCurveTo` 无 `moveTo` 的全离线点轮廓）。
6. **居中与越界** `center_cjk.py`：超格字形等比缩入（U+3031/3032 ×0.655），汉字整体平移到均值 `(500,375)`，逐字回拉溢出，更新 lsb。
7. **合并** `merge_fonts.py`（拉丁优先，丢 `vhea/vmtx`）。
8. **改名** `rename_font.py`：写入家族/子家族/中文名/版权/描述；清除 nameID ≥256 及 GSUB FeatureParams 的 256+ 引用；不再写 Mac platform 1 记录；Medium 置 REGULAR 位。
9. **度量** `fix_metrics.py`：hhea/OS2 = 1000 / -250 / 0，capHeight 735，xHeight 520。
10. **展开嵌套复合字形** `flatten_nested.py`（544 个）。
11. **旧框线对齐** `align_boxdrawing.py`：U+2500–259F 整体 +35（让 normalize 的统一映射输入坐标正确）。
12. **重建框线** `normalize_boxdrawing.py --style X`：128 个字符按 `config/metrics.json#box` 重建。
13. **拉丁细节** `polish_latin.py`：小写 ×1.03、6 个引号对齐。
14. **清理标志** `clean_glyf_flags.py`：只保留每个简单字形第一个点的 `OVERLAP_SIMPLE`。
15. **Hinting** `hint_ttf.py`：ttfautohint `-a nnn -l 6 -r 50 -G 200 -n`。
16. **收尾** `finalize.py`：`post` 3.0、`head.flags |= 8`、U+1CEB3 0→500、清残留 nameID≥256。
17. **校验** `validate.py`。
18. 全部字重完成后：`make_specimen.py` → `package_release.py`。

⚠️ `normalize_boxdrawing.py` 假设输入是「已执行 align_boxdrawing +35」的旧坐标，且三个字重旧坐标不同，均登记在 `OLD_COORDS`。改动流程顺序或新增字重时必须同步。

## 7. 关键设计数据

| 决策 | 值 | 依据 |
|---|---|---|
| 拉丁骨架 | Iosevka 34.9.2 Regular / Medium / Bold | 参数化、OFL、步进 500 |
| 汉字骨架 | 未来荧黑 Glow Sans SC Normal 0.93 Book / Medium / Bold | OFL；Book 与 Iosevka Regular 竖笔最接近 |
| 汉字长宽比 | x1.03 / y0.834（center-y 318） | 更扁、更舒展，宽高比约 1.21–1.24 |
| 几何化 | tolerance 8 | 保留未来荧黑几何曲线 |
| 灰度微调（内缩） | Regular 2.5 / Medium 2.0 / Bold 5.0 | 12–16 px CJK/Latin 比值 0.96–1.02 |
| 框线浅线 | Regular 70 / Medium 76 / Bold 82 | 横竖统一，Bold 相对 Regular +17% |
| 框线粗线 | Regular 136 / Medium 148 / Bold 160 | 与浅线比例约 1.95 |
| 双线间隙 | 56 | 双线总宽 `2T+56` |
| 圆弧半径 | 250 | 四角圆弧恰好切于单元格边界 |
| 引号区间 | y=434..793 | 直/弯引号高低统一 |
| 小写横向 | ×1.03 | 收紧留白，步进仍 500 |
| hinting | ttfautohint `-a nnn -l 6 -r 50 -G 200 -n` | 保持小字号拉丁灰度，同时补齐汉字指令 |

测试/设计细节见 `TEST.md` 与 `docs/design-brief.md`。

## 8. 测试与质量门

| 工具 | 检查内容 | 0.2.0 结果 |
|---|---|---|
| `build/validate.py` | UPM、步进、框线规范、越界、CJK 中心均值、引号/括号/数字、易混轮廓、hinting 覆盖、命名 | PASS ×3 |
| `tests/test_shaping.py` | HarfBuzz 整形（三字重，8105 汉字逐个 1000） | PASS ×3 |
| `tests/test_rendering.py` | Pillow/FreeType 10–16 px：易混 IoU、等宽、框线连续、灰度比 | PASS ×3 |
| `tests/test_browser_load.py` | Edge 无头 OTS 加载、16 px 宽度实测 | PASS ×3 |
| `tests/test_windows_gdi.ps1` | GDI+ 私有加载、18 px 10 拉丁 = 5 汉字 | PASS |
| `tests/test_windows_terminal.ps1` | Windows Terminal 1.25 临时安装、16 px 真实渲染、自动清理 | PASS |
| `build/check_fontbakery.py` | FontBakery universal（排除 file_size） | PASS，0 FAIL |
| 全量 `fontbakery check-universal` | 仅 `file_size` FAIL（15.5–16.4 MB > 9 MB） | 已记录取舍 |

## 9. 许可证、商标与合规

- 整体以 SIL OFL 1.1 发布；`LICENSE` 顶部保留本项目、Iosevka、Glow Sans、思源黑体版权声明，并声明保留字体名 `Kirinagi` 与 `雾栀`（OFL 1.1 条款 3）。
- 拉丁来自 Iosevka：Copyright 2015-2026, Renzhi Li（Belleve Invis），OFL 未声明保留字体名。
- 汉字来自未来荧黑：Copyright (c) 2020, Celestial Phineas；(c) 2021 Project Welai。上游思源黑体有保留名 `Source`；本项目主名称未使用 `Source`。
- 基础字体二进制不入库；发布包附 `OFL.txt` 与 `CREDITS.md`。
- 0.2.0 的轮廓内缩、框线重建、小写/引号调整均为本项目的衍生修改，仍受 OFL 1.1 约束；未引入任何其他来源字形。
- CNIPA 检索记录：`雾栀`（近似「云雾栀栀」在 43/35/32/30 类，不在 9/16/42 类）、`WUZHI` 第 9 类已有相同在先商标、`NEBRIGO` 已弃用、`KIRINAGI` 第 9/16/42 类用户反馈无问题。正式商用前请代理机构复核。

## 10. 已知限制

- 体积 15.5–16.4 MB/字重，高于 FontBakery 9 MB 阈值；单字重发布包合计 17.2 MB。
- 仅覆盖 8105 规范汉字：扩展 A 其余 6515、基本区其余 13160、扩展 B 其余 42684、兼容表意 512、半角假名 63 未覆盖；Powerline 22/56，无 Nerd Fonts 图标。
- 汉字源 OpenType 布局表已丢弃；无编程连字；无 Italic / 可变字重。
- `post` 3.0 不保存字形名；Mac platform 1 名称记录已移除。
- 无 CJK 原生手调 hinting（全字体采用 ttfautohint 自动 hint）；`-a nnn` 为灰度折中，不同渲染器略有差异。
- VS Code 行高需设为 1.25（或整数倍像素），否则框线竖线行间出现空隙。
- 小字号 12 px 下 `│` 在 FreeType 灰阶中为 2 列 42% 覆盖（总和与 Iosevka 原生 hinting 一致），并非断线；渲染测试「有墨」阈值须 <250。
- Windows Terminal 1.25 真实安装实测已通过并清理；未在真实 VS Code 窗口中重复安装测试（GDI+、Edge、FreeType 路径已覆盖）。
- FontBakery 仍有 13 类 WARN（Iosevka 自带备用字形/未用字形、GDEF 标记分类、无 kern、无 chws/vchw 等），非 FAIL。

## 11. 下一步候选

1. 在 GitHub 上创建 0.2.0 Release 并上传 `KirinagiMonoSC-0.2.0.zip`、预览图与更新说明。
2. 运行 `tests/test_windows_terminal.ps1` 复测 Windows Terminal 1.25 在 12/14/16 px 下的真实渲染并留存截图。
3. 若需更小体积：对 Iosevka 非必要备用字形做子集化，或提供 un-hinted 轻量版。
4. 扩覆盖：Powerline 剩余码位、半角假名、竖排标点、兼容汉字。
5. 如需更强原创性：高频字/左偏旁手工重画；Italic 或可变字重；Nerd Font 补丁版。
6. 按需补充编程连字（`=>`、`!=`、`->` 等）与 `chws`/`vchw` 特性。

## 12. 踩过的坑（0.2.0 新增）

- **框线旧坐标因字重而异**：Iosevka Regular / Medium / Bold 的旧框线边界不同（如浅竖线 215/285、211/289、205/295），`normalize_boxdrawing.py` 必须按字重查 `OLD_COORDS`，否则只有 Regular 生效、Medium/Bold 仍是旧线宽。
- **align_boxdrawing 不能省**：normalize 的旧坐标映射以「平移 +35 后」为输入；如果流程里漏掉 `align_boxdrawing.py`，所有框线会整体上移 35 单位（y 中心 340 而不是 375）。
- **双线坐标 344/406 与浅线边界重合**：判断某字形是否含双线横条时不能用 `{344,406}`，必须用双线独有的 `281/469`（各字重按 `OLD_COORDS` 取值）。
- **pathops 描边的 CONIC**：`Path.stroke(..., ROUND_JOIN)` 会生成 conic，直接 `pathops.op` 报 `UnsupportedVerbError: CONIC`；需 `boundary.convertConicsToQuads(0.25)` 后再做差。
- **内缩后出现全离线点轮廓**：侵蚀后个别小圆点（如 cid01094）变成全 off-curve 轮廓，`glyphSet.draw` 会没有 `moveTo` 直接 `qCurveTo(..., None)`；`geometrize.py` 需按 TrueType 规则以首尾离线点中点为隐含起点补 `moveTo`。
- **复合字形表头 yMin/yMax 不可靠**：`quotedblright` 等复合引号按表头算对齐会错位（Regular 的 `”` 变成 447..806）；`polish_latin.py` 必须从 `DecomposingRecordingPen` 的真实轮廓计算 y 范围。
- **引号里 201C/201D 与 22/27 都可能是复合字形**：全部用分解记录处理，不要只处理简单字形。
- **ttfautohint 在 12 px 的竖线不是断线**：`│` 渲染为 2 列 108/255 灰度（合计 216/255），阈值 <128 会误判为空；测试应用「非白即墨」阈值（<250）。
- **ttfautohint 默认/sss 会改变灰度平衡**：`-a qsq`（默认）与 `-a sss` 把 10–12 px 拉丁压细 12–17%，CJK/Latin 比升到 1.19–1.25；采用 `-a nnn` 才与内缩后的汉字匹配。
- **GSUB FeatureParams 残留 nameID**：删掉 name 表 257–275 后，GSUB 19 个 `ssXX` 的 `FeatureParams.UINameID` 仍引用它们，`ttx_roundtrip` 报缺 name 告警；`rename_font.py` 必须同步把 `FeatureParams` 置空。
- **FontBakery no_mac_entries / post 3.0 / head bit3**：Mac platform 1 记录会被判 FAIL；保留 39k 不规范的源字形名会被 `valid_glyphnames` 判 FAIL，`post` 3.0 一次性解决；hinted 字体必须设 `head.flags` bit3。
- **嵌套复合字形**：Iosevka 有 544 个引用复合字形的复合字形，FontBakery 报 FAIL；`flatten_nested.py` 只展开这些即可，不必展开全部 8k 复合字形。
- **Medium 的 fsSelection**：之前「Medium 既非 Bold 也非 Regular」导致 `opentype/fsselection` FAIL；FontBakery/OpenType 要求非粗非斜样式置 REGULAR 位，字重靠 `usWeightClass=500` 区分。
- **FontBakery `file_size` 不可绕**：8105 汉字 × 三字重 + CJK hinting 超过 9 MB；不应为过检查删 hinting，在 `check_fontbakery.py` 显式 `-x file_size` 并在 `TEST.md` 记录。
- **FontBakery freetype_rasterizer 与中文绝对路径**：本机仓库路径含中文时，直接传绝对路径会让 `freetype_rasterizer` 报 `freetype-crash`（freetype-py 打不开非 ASCII 路径）；`check_fontbakery.py` 先切换到仓库根目录并传相对路径（`dist/...`），即可稳定 PASS。
- **PowerShell 控制台乱码**：构建脚本输出中文在 GBK 控制台可能显示为 `????`，只是终端编码问题；设置 `[Console]::OutputEncoding = [Text.Encoding]::UTF8` 后可读。

## 13. Git 历史节点

| 提交 | 内容 |
|---|---|
| `9046419` … `23cdf8c` | 0.1.x 系列：骨架、Bold/Medium、8105 字、框线对齐、整形/浏览器/GDI/WT 测试、合规审核、命名切换 Kirinagi、调扁 x1.03/y0.834、汉简隶书试验、0.1.0 Release |
| 0.2.0 提交 | 灰度平衡、统一 hinting、框线重建、拉丁细节、FontBakery 修复、测试/CI/文档（见 `CHANGELOG.md`） |

## 14. 交接清单

- [x] 0.2.0 三字重构建完成并通过 validate / shaping / rendering / browser / GDI+ / Windows Terminal / FontBakery（排除 file_size）
- [x] 预览图 `tests/preview.png`、样张 `tests/specimen.html`、发布包 `dist/release/KirinagiMonoSC-0.2.0.zip`
- [x] README / CHANGELOG / TEST / missing-chars / design-brief / roadmap / handover 更新
- [ ] 在 GitHub 创建 0.2.0 Release 并上传 zip 与预览图
- [x] 已补跑 `tests/test_windows_terminal.ps1`（真实 Windows Terminal 安装测试，结束自动清理）
- [ ] 复核 CNIPA 商标（正式商用前）

## 15. 常用命令

```powershell
python build\build.py                         # 全量构建 + 校验 + 样张 + 打包
python build\build.py --styles Regular        # 只重建一个字重
python build\build.py --skip-package          # 不打包 zip
python build\validate.py dist\KirinagiMonoSC-Regular.ttf
python tests\test_shaping.py
python tests\test_rendering.py --preview
python tests\test_browser_load.py
python build\check_fontbakery.py
python build\report_coverage.py
pwsh -NoProfile -File tests\test_windows_gdi.ps1
```
