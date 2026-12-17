# 路线图

> 更新：2026-12-18（0.2.0）

## 0.2.0 已完成

- [x] 中拉灰度平衡：汉字轮廓等距内缩（2.5 / 2.0 / 5.0），12–16 px 灰度比收敛到 0.96–1.02
- [x] 统一 TrueType hinting：ttfautohint `-a nnn -l 6 -r 50 -G 200 -n`，CJK 覆盖率 99.5%+、框线 128/128
- [x] 重建 U+2500–U+257F 框线：浅 70/76/82、粗 136/148/160、双线间隙 56、圆弧半径 250、对角线裁剪进格
- [x] 汉字中心均值回中、U+3031/3032 缩入格内、全角/汉字/框线零越界
- [x] 小写 a–z 墨迹横向 ×1.03 收紧留白（步进 500）
- [x] ASCII 与弯引号统一 y=434..793；括号垂直中心一致；6/9 水平范围对称
- [x] `build/build.py` 统一入口、`build/fetch_sources.py`、`build/check_fontbakery.py`
- [x] FontBakery 关键项修复：嵌套复合字形、Mac 名称记录、post 3.0、head bit 3、ttx name 引用、零宽基字符、fsselection
- [x] 渲染层回归测试 `tests/test_rendering.py` 与自动预览 `tests/preview.png`
- [x] 文档：README、CHANGELOG、TEST、missing-chars、handover / design-brief 更新
- [x] CI 工作流 `.github/workflows/quality.yml`（下载源字体 → 构建 → 校验/FontBakery/渲染测试）

## 0.1.0 已完成（历史）

- [x] 命名方案、度量规范与仓库骨架
- [x] 基础字体选型与许可证确认（Iosevka 34.9.2 + 未来荧黑 0.93，均为 OFL 1.1）
- [x] ASCII、Latin-1、常用符号与框线（来自 Iosevka）
- [x] 8105 个通用规范汉字与全角标点
- [x] Regular / Medium / Bold 三字重
- [x] 网格校验、HarfBuzz 整形测试、浏览器加载测试、GDI+ 测试、VS Code 实测
- [x] 汉字长宽比（现行 x1.03 / y0.834，`center-y=318`）与 tolerance 8 几何化
- [x] 原创性与合规审核（见 `docs/audit-0.1.0.md`）
- [x] 本地发布包与 0.1.0 GitHub Release
- [x] `雾栀` / `WUZHI` / `KIRINAGI` CNIPA 检索与记录
- [x] 高频偏旁切角试验、骨架规则化试验（均不并入正式流程）
- [x] Medium 字重（Iosevka Medium + 未来荧黑 Normal Medium）
- [x] name 表清理：重写 8/9/10，移除 21/22 与 nameID 257–275
- [x] 汉简隶书方向笔形试验（雾栀等宽新隶试验版，仅试验）

## 待完成 / 后续候选

- [ ] 发布 0.2.0 Release 并上传 `KirinagiMonoSC-0.2.0.zip`、样张与更新说明
- [ ] 编程连字：当前预编译 Iosevka 不含 `=>`、`!=` 等连字，如需要可后续补充
- [ ] 扩展覆盖：半角假名、竖排标点、兼容汉字、Powerline 剩余 34 个码位
- [ ] Italic / Bold Italic 或可变字重（斜体需单独重绘弧度，不做单纯倾斜）
- [ ] Google Fonts 等发布渠道（可选）
- [ ] 若需要更强原创性：手工重画高频字骨架 / 整套左偏旁笔形重设计
- [ ] Nerd Font 补丁版本（可选，主字体保持干净）
- [ ] 进一步减小体积（按需子集化 Iosevka 备用字形，或提供 un-hinted 轻量版）
