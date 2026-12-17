# 汉简隶书方向笔形试验（Ma Shan Zheng 基底）

本目录的 `MaShanZheng-Regular.ttf` 仅用于「雾栀等宽新隶」笔形试验，不进入正式构建与发布包。

- 来源：Google Fonts / `google/fonts` 仓库 `ofl/mashanzheng/MaShanZheng-Regular.ttf`
- 项目页：https://github.com/googlefonts/mashanzheng
- 版本：Ma Shan Zheng Regular（UPM 1000，7,017 字形，6,638 / 8,105 通用规范汉字）
- 许可证：SIL Open Font License 1.1（见同目录 `OFL.txt`，未声明保留字体名）
- 版权：Copyright 2018 The Ma Shan Zheng Project Authors

## 用途

`build/hanslip_trial.py` 读取本字体，对汉字轮廓做压扁（y≈0.74）、轻微斜势（shear≈0.065）与居中处理，再替换到雾栀等宽新黑骨架中生成试验字体 `dist/trial/KirinagiXinli-Trial-Regular.ttf`。

试验字体仅用于风格验证，不是最终生产字体：Ma Shan Zheng 是毛笔行楷而非严格隶书，且只覆盖 6,638 / 8,105 个通用规范汉字；最终版需要自研或重塑笔形、补全字形并取得完整授权链。
