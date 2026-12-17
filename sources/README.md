# 基础字体

基础字体文件体积较大且各自有独立许可证，不纳入版本库。

## 拉丁骨架（当前：Iosevka）

- 发布页：https://github.com/be5invis/Iosevka/releases
- 实际使用：34.9.2，`Iosevka-Regular.ttf` / `Iosevka-Medium.ttf` / `Iosevka-Bold.ttf`（`Iosevka-Medium.ttf` 从 `PkgTTF-Iosevka-34.9.2.zip` 解压）
- 许可证：SIL Open Font License 1.1
- 放入目录：`sources/latin/`

## 汉字骨架（当前：未来荧黑 Glow Sans SC Normal）

- 项目：https://github.com/welai/glow-sans
- 实际使用：v0.93，`GlowSansSC-Normal-Book.otf`（Regular）/ `GlowSansSC-Normal-Medium.otf`（Medium）/ `GlowSansSC-Normal-Bold.otf`（Bold）
- 许可证：SIL OFL 1.1
- 放入目录：`sources/cjk-glow/`，详见该目录下的 README

## 备选

- 思源黑体 Source Han Sans SC 2.005R（OFL 1.1，保留字体名 `Source`），已下载在 `sources/cjk/`

## 注意

- 衍生字体必须改名，不能使用基础字体的保留字体名
- 构建产物必须保留基础字体的版权声明与 OFL 许可证
- 在 `AUTHORS.md` 中登记实际使用的基础字体名称与版本
- 合并前请确认两份基础字体的轮廓格式一致（同为 TrueType 或同为 CFF）
