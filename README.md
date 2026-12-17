# 雾栀（Kirinagi）等宽字体

雾栀等宽新黑（Kirinagi Mono SC）是一款面向中文编程场景的开源免费等宽新黑体（monospaced neo-grotesque sans-serif）。拉丁字母、数字与符号使用 Iosevka 的等宽骨架；汉字使用未来荧黑 Glow Sans SC 的几何化字形，经长宽比调整与曲线折线化处理，与拉丁部分共享同一套度量。

- 英文家族名：`Kirinagi Mono SC`
- 中文家族名：`雾栀等宽新黑`
- 许可证：SIL Open Font License 1.1，见 [`LICENSE`](LICENSE)
- 当前状态：0.1.0 已发布（Regular / Medium / Bold）

## 下载

- 发布页：[GitHub Releases · Kissshot-2003/kirinagi-mono-sc](https://github.com/Kissshot-2003/kirinagi-mono-sc/releases/latest)
- 0.1.0 发布包：`KirinagiMonoSC-0.1.0.zip`，包含 Regular / Medium / Bold 三个字重、`OFL.txt`、`CREDITS.md`、`README.md` 与 `specimen.html`

## 设计目标

- **严格等宽网格**：拉丁步进 500，汉字与全角标点步进 1000（`unitsPerEm = 1000`）
- **几何化气质**：Iosevka 的方正拉丁 + 未来荧黑的几何汉字；汉字按 x1.03 / y0.834 调整长宽比（更扁、更舒展）并做 tolerance 8 几何化
- **编程可读性优先**：`0/O`、`1/l/I`、`rn/m` 可区分，框线字符跨格连续
- **汉字基于开源字体重构**：遵守 OFL 保留字体名条款，衍生字体必须改名

## 度量规范

| 项目 | 值 | 说明 |
|---|---|---|
| unitsPerEm | 1000 | 与基础字体一致 |
| 拉丁步进 | 500 | 等宽单元格 |
| 汉字 / 全角步进 | 1000 | 必须等于 2 × 拉丁 |
| 半角标点 | 500 | |
| 汉字墨宽 | 由字形决定 | 步进固定 1000 |

具体数值在 [`config/metrics.json`](config/metrics.json)，设计原则在 [`docs/design-brief.md`](docs/design-brief.md)。

## 目录结构

```
雾栀字体/
├── build/          # 构建、合并、改名、检查、样张脚本
├── config/         # 命名与度量配置
├── data/           # 字符集等构建数据
├── docs/           # 设计纲要与路线图
├── sources/        # 基础字体（不入库，见 sources/README.md）
├── tests/          # 测试与生成的样张
├── dist/           # 构建产物（不入库）
├── AUTHORS.md      # 作者与基础字体致谢
├── LICENSE         # SIL Open Font License 1.1
└── README.md
```

## 获取基础字体

基础字体体积大、许可证独立，不纳入版本库。下载地址与注意事项见 [`sources/README.md`](sources/README.md)。

## 构建

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 一键构建：裁剪 → 轮廓转换 → 长宽比 → 几何化 → 合并 → 改名 → 度量 → 框线对齐 → 清理标志 → 校验 → 样张 → 打包
.\build\build.ps1
```

基础字体路径在 `build\build.ps1` 顶部的 `$latinSources` / `$cjkSources` 中配置：拉丁使用 `sources\latin\Iosevka-Regular.ttf` / `Iosevka-Medium.ttf` / `Iosevka-Bold.ttf`，汉字使用 `sources\cjk-glow\GlowSansSC-Normal-Book.otf` / `GlowSansSC-Normal-Medium.otf` / `GlowSansSC-Normal-Bold.otf`。`Iosevka-Medium.ttf` 可直接从 `sources\latin\PkgTTF-Iosevka-34.9.2.zip` 解压。字符集来自 `data\general-standard-8105.txt` 与 `data\test-chars.txt`。产物在 `dist\`，发布包在 `dist\release\`，样张在 `tests\specimen.html`。

## 路线图

分阶段计划见 [`docs/roadmap.md`](docs/roadmap.md)，交接说明见 [`docs/handover.md`](docs/handover.md)。

## 贡献

欢迎提交字形修正、度量问题与测试样张。提交前请先跑一遍 `python build/validate.py`。

## 致谢

基础字体、参考项目与灵感来源见 [`AUTHORS.md`](AUTHORS.md)。

## 许可证

本项目（字体、构建脚本与文档）以 SIL Open Font License 1.1 发布，详见 [`LICENSE`](LICENSE)。
`LICENSE` 中声明保留字体名 `Kirinagi` 与 `雾栀`：修改版不得在主要字体名中使用这两个名称（OFL 1.1 条款 3），除非获得书面许可；基础字体的版权声明与致谢见 [`AUTHORS.md`](AUTHORS.md)。
