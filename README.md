# 雾栀（Kirinagi）等宽新黑

雾栀等宽新黑（Kirinagi Mono SC）是一款面向中文编程场景的开源免费等宽新黑体（monospaced neo-grotesque sans-serif）。拉丁字母、数字与符号使用 Iosevka 的等宽骨架；汉字使用未来荧黑 Glow Sans SC 的几何化字形，经长宽比调整、曲线折线化、灰度平衡与统一 TrueType hinting 处理，与拉丁部分共享同一套 1000 UPM 双宽网格。

- 英文家族名：`Kirinagi Mono SC`
- 中文家族名：`雾栀等宽新黑`
- 当前构建版本：**0.2.0**（Regular / Medium / Bold 三字重）
- 许可证：SIL Open Font License 1.1，见 [`LICENSE`](LICENSE)
- 变更记录：[`CHANGELOG.md`](CHANGELOG.md)；测试与已知问题：[`TEST.md`](TEST.md)

![雾栀等宽新黑 0.2.0 预览](tests/preview.png)

## 下载

- 发布页：[GitHub Releases · Kissshot-2003/kirinagi-mono-sc](https://github.com/Kissshot-2003/kirinagi-mono-sc/releases/latest)
- 本地构建发布包：`dist/release/KirinagiMonoSC-0.2.0.zip`（约 17 MB），包含：
  - `KirinagiMonoSC-Regular.ttf` / `Medium.ttf` / `Bold.ttf`
  - `OFL.txt`、`CREDITS.md`、`README.md`、`specimen.html`

## 0.2.0 优化要点

- **中拉灰度平衡**：按轮廓等距内缩（Regular 2.5 / Medium 2.0 / Bold 5.0 设计单位）微调汉字墨量；12–16 px 下中文与拉丁按单元格归一后的灰度比值由约 1.04–1.15 收敛到 **0.96–1.02**。
- **统一 TrueType hinting**：合并后用 `ttfautohint` 为全字体生成指令，补齐了 8105 个汉字此前完全没有 hinting 的缺口（CJK 指令覆盖率 99.5%+，框线 128/128）；10–16 px 下轮廓更清晰稳定。
- **框线/制表符重建**：U+2500–U+257F 共 128 个字符按同一规范重建——浅线 70/76/82、粗线 136/148/160（Regular/Medium/Bold），双线间隙统一 56，四角圆弧半径 250，对角线裁剪到单元格内；消除横竖线宽差、双线错位与粗体框线过粗。
- **汉字居中与溢出修正**：8105 个通用规范汉字整体回中后中心均值约 `(499.6–499.9, 374.6–375.4)`，任何汉字/全角标点/框线均不越出单元格；超格的 U+3031/3032 等比缩入格内。
- **拉丁细节**：小写 `a–z` 墨迹横向放宽 3% 收紧留白（步进仍 500）；ASCII/弯引号统一到 `y=434..793`；`0/O`、`1/I/l/i`、`rn/m`、数字 6/9 保持可区分。
- **发布质量**：展开 544 个嵌套复合字形、清除 GSUB 对 256+ nameID 的残留引用、移除 Mac platform 1 名称记录、`post` 3.0、`head` 整数 PPEM 标志、修正零宽基字符 U+1CEB3；通过 FontBakery universal 检查（除有意保留的 `file_size` 体积提示外无 FAIL）。

## 设计目标与度量规范

- **严格等宽网格**：拉丁步进 500，汉字与全角标点步进 1000（`unitsPerEm = 1000`）
- **几何化气质**：Iosevka 的方正拉丁 + 未来荧黑的几何汉字；汉字按 x1.03 / y0.834 调整长宽比（更扁、更舒展，`center-y = 318`）并做 `tolerance 8` 几何化
- **编程可读性优先**：`0/O`、`1/l/I`、`rn/m` 可区分，框线跨格连续，引号与括号垂直对齐
- **中文小字优先**：10–16 px 终端/编辑器下中拉灰度接近，汉字笔画不糊
- **合规**：遵守 OFL 保留字体名条款，衍生字体已改名，保留基础字体完整版权声明

| 项目 | 值 | 说明 |
|---|---|---|
| unitsPerEm | 1000 | 与基础字体一致 |
| 拉丁步进 | 500 | 等宽单元格 |
| 汉字 / 全角步进 | 1000 | 必须等于 2 × 拉丁 |
| 框线 / 方块步进 | 500 | U+2500–U+259F |
| 行框 | 1000 / -250 / 0 | 1.25 em；终端/编辑器行高建议 1.25 |
| 汉字长宽比 | x1.03 / y0.834 | 仅缩放墨迹，不改步进 |
| 框线线宽（Regular/Medium/Bold） | 浅 70/76/82；粗 136/148/160 | 双线间隙 56，圆弧半径 250 |
| 灰度微调（轮廓内缩） | 2.5 / 2.0 / 5.0 | Regular / Medium / Bold |

具体数值在 [`config/metrics.json`](config/metrics.json)，设计原则与历史测量在 [`docs/design-brief.md`](docs/design-brief.md)。

## 终端与编辑器配置

安装字体后，在终端或编辑器里指定 `Kirinagi Mono SC`（中文名 `雾栀等宽新黑`）：

**Windows Terminal `settings.json` 片段**

```json
{
  "profiles": {
    "defaults": {
      "font": {
        "face": "Kirinagi Mono SC",
        "size": 14,
        "weight": "regular"
      }
    }
  }
}
```

**VS Code `settings.json`**

```json
{
  "editor.fontFamily": "'Kirinagi Mono SC', 'Cascadia Mono', Consolas, monospace",
  "editor.fontSize": 14,
  "editor.lineHeight": 1.25,
  "terminal.integrated.fontFamily": "'Kirinagi Mono SC', monospace",
  "terminal.integrated.fontSize": 14
}
```

> 行高请保持 **1.25**（或与之成整数倍的像素值，例如 16 px 字号配 20 px 行高）。VS Code 若把行高拉到 1.5（如 16 px 配 24 px），框线竖线会在行间出现间隙——这是行距大于字形行框所致，不是框线字形断裂。

**Neovim (`init.lua`)**

```lua
vim.o.guifont = "Kirinagi Mono SC:h14"
vim.o.linespace = 0
-- 终端内使用时，由终端模拟器指定字体与 1.25 行高即可
```

## 字符覆盖与缺失清单

当前码位总数 **16,027**，包括：

- 基础 ASCII 95/95、Latin-1 增补 96/96、CJK 标点 64/64、全角 ASCII 96/96
- 框线 U+2500–U+257F 128/128、方块元素 U+2580–U+259F 32/32、几何图形 U+25A0–U+25FF 96/96
- 《通用规范汉字表》8105 字全部覆盖（基本区 7832 + 扩展 A 237 + 扩展 B 36）
- 常用标点 U+2000–U+206F 覆盖 94/112（缺少 18 个不可见控制/双向格式符，正常排版不需要）
- Powerline 符号 U+E0A0–U+E0D7 覆盖 22/56（已覆盖常用分隔符 U+E0B0–U+E0BF 等，未打包 Nerd Fonts 图标）

有意未覆盖 / 缺失：

| 范围 | 覆盖情况 | 说明 |
|---|---|---|
| 半角片假名 U+FF61–U+FF9F | 0/63 | 未纳入，可后续扩展 |
| CJK 扩展 A 其余字 | 仅 237 个规范字 | 非《通用规范汉字表》的扩展 A 字未覆盖 |
| CJK 扩展 B 及以后 | 仅 36 个规范字 | 生僻字/古籍字未覆盖 |
| CJK 兼容表意文字 U+F900–U+FAFF | 0/512 | 未覆盖 |
| Powerline 其余 34 个码位 | 22/56 | 预留位置，未全部补齐 |
| Nerd Fonts 图标区 | 未打包 | 主字体保持干净，可后续出 Nerd Font 补丁版 |
| 竖排标点、半角假名、其它符号扩展 | 未覆盖 | 见 `docs/roadmap.md` |
| 编程连字（`=>`、`!=`、`->` 等） | 无 | 预编译 Iosevka 不携带连字 |

完整覆盖明细可用 `python build/report_coverage.py` 复现，详细清单见 [`docs/missing-chars.md`](docs/missing-chars.md)。

## 目录结构

```
雾栀字体/
├── build/
│   ├── build.py             # 统一构建入口（build.ps1 仅做转发）
│   ├── fetch_sources.py     # 下载并解压基础字体（CI/新环境）
│   ├── adjust_cjk_weight.py # 汉字轮廓内缩，微调中拉灰度
│   ├── center_cjk.py        # 汉字网格居中、超格缩入与溢出拉回
│   ├── normalize_boxdrawing.py # 重建 U+2500–257F 框线
│   ├── polish_latin.py      # 小写收紧与引号对齐
│   ├── flatten_nested.py    # 展开嵌套复合字形
│   ├── hint_ttf.py          # ttfautohint 统一 hinting
│   ├── finalize.py          # post 3.0 / head 标志 / 零宽修正
│   ├── validate.py          # 度量、命名、框线、居中、引号、hinting 校验
│   ├── check_fontbakery.py  # FontBakery universal 质量门
│   └── ...                  # 其余裁剪、合并、改名、打包脚本
├── config/                  # names.json、metrics.json
├── data/                    # 字符集等构建数据
├── docs/                    # 设计纲要、路线图、审核、交接、缺失字清单
├── sources/                 # 基础字体（不入库，见 sources/README.md）
├── tests/                   # 整形/渲染/浏览器/GDI+ 测试与样张
├── dist/                    # 构建产物与发布包（不入库）
├── AUTHORS.md / LICENSE / README.md / CHANGELOG.md / TEST.md
```

## 获取基础字体

基础字体体积大、许可证独立，不纳入版本库。新环境可一键下载：

```powershell
python build/fetch_sources.py
```

或按 [`sources/README.md`](sources/README.md) 手动放入 `sources/latin/` 与 `sources/cjk-glow/`。字符集来自 `data/general-standard-8105.txt` 与 `data/test-chars.txt`。

## 构建

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 一键构建（Regular / Medium / Bold）+ 校验 + 样张 + 打包
python build/build.py
# 或兼容入口
.\build\build.ps1
```

构建流程：

1. 裁剪未来荧黑汉字子集，CFF → TrueType
2. 长宽比 x1.03 / y0.834（`center-y=318`），只缩放墨迹不改步进
3. 轮廓内缩微调灰度（`skia-pathops`）
4. `tolerance 8` 几何化折线
5. 汉字整体居中、超格缩放与溢出拉回
6. 与 Iosevka 拉丁合并 → 改名 → 统一度量
7. 展开嵌套复合字形 → 框线对齐 → 重建 128 个框线字符
8. 小写收紧 3%、引号对齐 → 清理 `OVERLAP_SIMPLE` 标志
9. `ttfautohint -a nnn -l 6 -r 50 -G 200 -n` 生成统一 TrueType hinting
10. `finalize.py` 收尾（`post` 3.0、`head` bit 3、零宽符号修正）
11. `validate.py` 结构校验 → 生成样张 → 打包发布版

## 测试与质量门

```powershell
python build/validate.py dist\KirinagiMonoSC-Regular.ttf
python tests/test_shaping.py
python tests/test_rendering.py --preview
python tests/test_browser_load.py
pwsh -NoProfile -File tests\test_windows_gdi.ps1
python build/check_fontbakery.py
```

各测试说明与最新结果见 [`TEST.md`](TEST.md)。

## 路线图

分阶段计划见 [`docs/roadmap.md`](docs/roadmap.md)，交接说明见 [`docs/handover.md`](docs/handover.md)。

## 贡献

欢迎提交字形修正、度量问题与测试样张。提交前请至少运行：

```powershell
python build/validate.py dist\KirinagiMonoSC-Regular.ttf
python tests\test_shaping.py
python tests\test_rendering.py
python build\check_fontbakery.py
```

## 致谢

基础字体、参考项目与灵感来源见 [`AUTHORS.md`](AUTHORS.md)。

## 许可证

本项目（字体、构建脚本与文档）以 SIL Open Font License 1.1 发布，详见 [`LICENSE`](LICENSE)。
`LICENSE` 中声明保留字体名 `Kirinagi` 与 `雾栀`：修改版不得在主要字体名中使用这两个名称（OFL 1.1 条款 3），除非获得书面许可；基础字体的版权声明与致谢见 [`AUTHORS.md`](AUTHORS.md)。
