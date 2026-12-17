# 雾栀等宽新隶 · 汉简隶书方向笔形试验（2026-12-17）

> 试验版，非正式发布字体；不进入 0.1.0 发布包，也不替代正式字体。

## 目标

探索「更扁、横向舒展、带毛笔笔意」的汉简隶书方向，作为独立于「雾栀等宽新黑」与预告中「雾栀等宽新魏」的新风格。

## 方案

- 笔形基底：Ma Shan Zheng Regular（SIL OFL 1.1，Copyright 2018 The Ma Shan Zheng Project Authors），只替换汉字与全角标点轮廓。
- 拉丁、框线、度量与 name 表骨架沿用雾栀等宽新黑 Regular（Iosevka 拉丁 + 1000 步进 + 1.25em 行框）。
- 轮廓处理：水平 `x1.02`、垂直压扁 `y0.74`、垂直斜势 `shear=0.065`（约 3.7°）、视觉中心 `y=376`；逐字检查不超出 1000 单元格，超出者等比缩小（64 个字形）。
- 生成脚本：`build/hanslip_trial.py`
- 输出（本地，`dist/` 不入库）：`dist/trial/KirinagiXinli-Trial-Regular.ttf`
- 样张：`docs/promo/xinli-trial.png`

## 当前结果

- 替换字形 6,732 个（汉字 + 全角标点）。
- 覆盖 **6,638 / 8,105** 个通用规范汉字；缺 1,467 个（这些字在试验字体中保留原新黑字形回退）。
- 仅 Regular 一个字重。
- 观感：明显更扁、带毛笔起收与斜势，混排和 16px 小字仍可读；但 Ma Shan Zheng 本质是毛笔行楷，不是严格隶书，尚未做真正的蚕头燕尾、波磔、中宫收紧等隶书笔形。
- 许可：Ma Shan Zheng 为 SIL OFL 1.1（见 `sources/hanslip/OFL.txt`）；试验字体 nameID 0 已写明 Ma Shan Zheng 与 Iosevka 来源。若未来正式发布，须整体以 OFL 1.1 发布、保留完整版权声明，并补入 `AUTHORS.md` / 发布包 `CREDITS.md`。

## 复现

```powershell
# 1. 先按 sources/hanslip/README.md 下载 MaShanZheng-Regular.ttf 到 sources/hanslip/
# 2. 确保已构建正式字体 dist/KirinagiMonoSC-Regular.ttf
python build\hanslip_trial.py
```

## 下一步

1. 先定路线：汉简隶书是独立新风格（建议名「雾栀等宽新隶」），与预告的「雾栀等宽新魏」分开推进。
2. 若追求更纯正的汉简隶书：以该试验为起点，重塑横画（蚕头、波磔 / 燕尾）、捺画舒展、方圆转折与竖画缩短；建立自研笔形 / 部件库，减少对行楷基底的长期依赖。
3. 补全 8,105 个通用规范汉字与全角标点，补 Medium / Bold。
4. 完成网格、框线、命名、许可与多引擎渲染校验后，再决定是否纳入正式发布。
