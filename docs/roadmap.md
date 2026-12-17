# 路线图

> 更新：2026-12-17

## 已完成

- [x] 命名方案、度量规范与仓库骨架
- [x] 基础字体选型与许可证确认（Iosevka 34.9.2 + 未来荧黑 0.93，均为 OFL 1.1）
- [x] ASCII、Latin-1、常用符号与框线（来自 Iosevka）
- [x] 8105 个通用规范汉字与全角标点
- [x] Regular / Medium / Bold 三字重
- [x] 网格校验、HarfBuzz 整形测试、浏览器加载测试、GDI+ 测试、VS Code 实测
- [x] 汉字长宽比（现行 x1.04/y0.834，2026-12-17 从 x1.03/y0.97 调扁）与几何化（tolerance 8）
- [x] 原创性与合规审核（见 `docs/audit-0.1.0.md`）
- [x] 本地发布包 `dist/release/KirinagiMonoSC-0.1.0.zip`
- [x] `雾栀` / `WUZHI` CNIPA 检索（2026-12-16）；`NEBRIGO` 第 9/16/42 类无结果但已弃用
- [x] 高频偏旁切角试验（10 偏旁 × 100 字，见 `tests/radical-compare.html`）
- [x] Windows Terminal 1.25 真实安装实测（16px 网格对齐、Bold、框线正常，见 `tests/test_windows_terminal.ps1`）

## 待完成

- [ ] 编程连字：当前预编译 Iosevka 不含 `=>`、`!=` 等连字，如需要可后续补充
- [ ] 扩展示例之外的标点与符号（竖排标点、半角假名、兼容汉字等）
- [ ] 小字号 hinting 与灰度测试
- [x] Medium 字重（Iosevka Medium + 未来荧黑 Normal Medium，500/1000，2026-12-17）
- [x] 名称元数据清理：重写 nameID 8/9/10、移除 21/22，风格描述定为「等宽新黑体」
- [ ] Italic 或可变字重
- [x] `KIRINAGI` CNIPA 第 9、16、42 类检索（2026-12-17 完成，反馈无问题）
- [x] 清除 nameID 257–275 其他字体样式名，name 表仅保留 0–17
- [x] 新黑汉字调扁（x1.03 / y0.834，2026-12-17）
- [x] 汉简隶书方向笔形试验（雾栀等宽新隶试验版，见 `docs/hanslip-trial.md`，仅试验）
- [x] 建 GitHub 仓库并发布 0.1.0 Release（`Kissshot-2003/kirinagi-mono-sc`，2026-12-17）
- [ ] 若需要更强原创性：手工重画高频字骨架
