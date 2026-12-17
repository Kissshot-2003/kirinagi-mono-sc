# 0.1.0 原创性与合规审核

> 本文是技术层面的审核记录，不构成法律意见。正式商用或发布前，请咨询知识产权律师。

## 1. 来源审计

| 部分 | 来源 | 许可证 |
|---|---|---|
| 拉丁、符号、框线 | Iosevka 34.9.2（Renzhi Li / Belleve Invis） | SIL OFL 1.1 |
| 汉字、全角标点 | 未来荧黑 Glow Sans SC Normal 0.93（Celestial Phineas / Project Welai），使用 Book、Medium 与 Bold | SIL OFL 1.1 |

- 构建过程只使用了上述两款基础字体（`build/build.ps1`），没有引入其他字形。
- 未来荧黑本身基于思源黑体衍生，上游字形设计者包括 Ryoko NISHIZUKA、Paul D. Hunt 等，已在 `AUTHORS.md` 中致谢。
- 名称表检查：未出现 `Sarasa`、`Luocheng`、`Microsoft`、`Apple`、`Google`、`Glow` 等字体或厂商名。
- 版权声明保留在字体 name 表（nameID 0）中，同时随发布包附带 `OFL.txt` 与 `CREDITS.md`。

## 2. 许可证合规

- [x] 衍生字体整体以 OFL 1.1 发布（`LICENSE`）
- [x] 主字体名未使用基础字体的保留名
- [x] 保留基础字体的版权声明
- [x] 不单独出售字体
- [x] 发布包包含许可证全文
- [x] 未在名称中使用其他厂商商标

## 3. 字形相似度

方法：样字渲染后裁到墨迹边界、归一化到 128×128，计算墨迹 IoU（交并比）。
1.000 表示完全重合。样本：汉字 `中国永的一人大字体`，拉丁 `age m0O1lI`。

| 对比字体 | 汉字 IoU | 拉丁 IoU | 性质 |
|---|---|---|---|
| Sarasa Mono SC | 0.833 | 1.000 | 开源，Iosevka + 思源黑体 |
| 洛橙等宽 | 0.833 | 0.994 | 基于 Sarasa 的衍生字体 |
| 微软雅黑 | 0.730 | 0.676 | 商业字体 |
| 黑体 SimHei | 0.732 | 0.621 | 商业字体 |
| 等线 DengXian | 0.628 | 0.530 | 商业字体 |
| 宋体 SimSun | 0.462 | 0.522 | 商业字体 |
| Consolas | 0.264 | 0.732 | 商业字体（无汉字） |

> 以上为 2026-12-16 汉字居中修正与改名 Kirinagi 后的重新测量值（此前 Sarasa 为 0.828）。
> 内部查重：8105 个通用规范汉字中轮廓完全相同的字形组数为 0。

解读：

- 切换到未来荧黑后，与 Sarasa 的汉字相似度从 0.968 降到 **0.828**，与商业黑体（0.62–0.74）处于同一区间，不再明显偏向某个同源字体。
- 拉丁部分仍是 Iosevka，与 Sarasa 的拉丁完全一致（0.994–1.000），这是同为 OFL 拉丁骨架的预期结果。
- 与宋体、Consolas 的差异明显，说明不是跨字体的拼合。
- 浏览器兼容性：Chromium 的 OTS 校验通过（已修复合并后 `OVERLAP_SIMPLE` 标志不合规的问题），Regular、Medium 与 Bold 均可在浏览器中加载。

## 4. 名称检查

> 以下为旧英文名 `Wuzhi` 阶段的网络检索记录；2026-12-16 的 CNIPA 实际查询与改名决定见第 8 节。

- 在线检索未发现名为 `Wuzhi Mono` 或 `雾栀` 的字体；相近的 `Wudoo Mono`、`Usuzi` 均为不同的拉丁字体。
- GitHub 仓库检索 `wuzhi font`、`wuzhi mono`、`雾栀 字体`、`wuzhi typeface` 均为 0 条结果。
- 普通网络检索未发现以「雾栀」命名的字体或商标记录；茶饮行业有「云雾栀子青」等近似词，但与字体类别不相关。
- **CNIPA（中国商标网）的官方商标查询需要人工验证，本次未完成**。正式发布前请到官方渠道检索第 9 类（计算机软件/字体）、第 42 类（设计服务），并检查 GitHub 组织名与域名占用。

## 5. 风险与建议

| 风险 | 说明 | 建议 |
|---|---|---|
| 仍是衍生字体 | 汉字来自未来荧黑（再上游是思源黑体），不是原创骨架 | 若追求强原创性，需真正重画汉字骨架 |
| 思源系字体众多 | 上游同源字体多，撞脸概率存在 | 依赖 OFL 来源的合法性，保留完整声明 |
| 商标风险 | `雾栀`/`Wuzhi` 未做官方检索 | 发布前查 CNIPA、GitHub、域名 |
| 法律判断 | 字体设计版权因法域而异 | 商用前咨询知识产权律师 |

## 6. 结论

当前版本在**来源与许可证层面是干净的**：全部轮廓来自 OFL 授权字体，衍生字体合规，没有混入其他字体的数据。

换用未来荧黑后，与 Sarasa 等思源系字体的相似度明显下降（0.968 → 0.828），原创性有所提升；但它依然是衍生设计，不是原创骨架。若要追求更强的原创性，下一步应是重画高频汉字的骨架与笔形，而不是继续做度量微调。

## 7. 发布前复查（2026-12-16）

复查项目与结果：

- 仓库：工作区干净，最新提交包含全部修复；基础字体不入库，仓库体积很小。
- 产物：`dist\` 三个字重与 `dist\release\KirinagiMonoSC-0.1.0.zip` 中的字体 SHA-256 一致；发布包内含最新字体、OFL、CREDITS、README、specimen。
- 质量门全部通过：`validate.py`（Regular/Medium/Bold）、`tests\test_shaping.py`、`tests\test_browser_load.py`、`build\audit_similarity.py`。
- 真实环境：VS Code 1.126.0 临时安装实测通过；Windows Terminal 1.25 临时安装实测通过（`tests\test_windows_terminal.ps1`）；Windows GDI+ 私有加载通过；浏览器 OTS 通过。
- 文档修正：更新 README 的构建说明与设计描述、重写 `docs/roadmap.md`、更新 `tests/README.md`；记录 VS Code 行高与框线、默认包无编程连字等注意事项。

遗留事项：

- Windows Terminal 已实测（2026-12-17）。
- 预编译 Iosevka 不含 `=>`/`!=` 等编程连字，属于当前版本的已知缺口。
- CNIPA 官方商标检索需人工完成。

## 9. 增补：Medium 字重（2026-12-17）

- 来源：Iosevka 34.9.2 `Iosevka-Medium.ttf` + 未来荧黑 0.93 `GlowSansSC-Normal-Medium.otf`，仍为 OFL 1.1，不引入新来源。
- 元数据：`Kirinagi Mono SC Medium` / `雾栀等宽 中等`，PostScript 名 `KirinagiMonoSC-Medium`，`usWeightClass=500`，`fsSelection` 不置 Bold/Regular 位，`macStyle=0`。
- 网格与结构：57,433 字形、16,027 码位；Latin 500 / CJK 1000；`validate.py`、`test_shaping.py`、`test_browser_load.py` 三个字重全部通过。
- 发布包已更新为包含 Regular / Medium / Bold 三个字重（`KirinagiMonoSC-0.1.0.zip`，13.6 MB）。

## 10. 名称元数据清理与风格描述（2026-12-17）

- 正式家族名保持「雾栀等宽 / Kirinagi Mono SC」；风格描述「等宽新黑体 / monospaced neo-grotesque sans-serif」写入 nameID 10（中英文）与 README、样张、发行包说明。
- 清理 `rename_font.py` 此前未覆盖的基础字体身份字段：nameID 8（Manufacturer）、9（Designer）改写为 `Kirinagi (雾栀) Font Project`；nameID 10 重写为雾栀自己的中英文描述；移除 nameID 21/22（原为 `Iosevka` / `Regular` 的 WWS 名称）。
- 版权字段（nameID 0）继续保留 Iosevka 与 Glow Sans 的完整版权与 OFL 声明；GSUB `ss01`–`ss20` 对应的 nameID 257+ 样式名属于特性名称，保留不动。
- `validate.py` 的保留名检查从主名称字段扩展到全部身份与描述字段（1/2/3/4/6/8/9/10/16/17/18/21/22），并新增两项检查：中文描述（nameID 10, lang 0x804）必须包含「等宽新黑体」；WWS Family（nameID 21）若存在必须等于家族名。

## 8. CNIPA 商标检索与改名决定（2026-12-16）

通过 Edge 登录 CNIPA 商标网上检索系统，检索日期 2026-12-16，系统数据截至 2026-12-14（官方注明仅供参考，不具有法律效力）。

### 中文「雾栀」：7 条，没有完全相同的「雾栀」

| 商标 | 申请/注册号 | 类别 | 申请人 | 状态 |
|---|---|---|---|---|
| 云雾栀子 | 82158784 | 43 / 32 | 宁波本味商业管理有限公司 | 无效（已查 43 类详情） |
| 云雾栀子青 | 75491034 | 30 | 古茗科技集团有限公司 | 无效（已查详情） |
| 云雾栀栀（4 件同批） | 73183909 / 73182409 / 73181897 / 73164976 | 43 / 35 / 32 / 30 | 菓子熟了（南京）食品有限公司 | 43、35 类已核实为有效注册商标，专用权至 2034-01-27；32、30 类同批未逐一打开 |

结论：无与「雾栀」完全相同的在先商标；含「雾栀」的有效商标不在第 9、16、42 类。

### 英文 `WUZHI`：核心第 9 类已有在先商标

- 不限类别检索 `WUZHI`：287 件（含子串匹配）
- 限第 9 类：14 件，包括：
  - `WUZHI`，申请号 47062897，申请日 2020-06-08，申请人 青岛无治智能科技有限公司
  - `Wuzhi`（70162273）、`Wuzhi Power`（76048072）、`Wuzhi Audio`、`Kaiwuzhi OS`、`XiWuZhiNeng` 等
- 限第 16 类：3 件（未逐条打开）
- 第 42 类与 `雾栀` 在 9/16/42 类的交叉验证尚未完成

### 改名决定（经历两次）

1. 第一次：英文名 `Wuzhi Mono SC` → `Nebrigo Mono SC`（取自 Nebula + 拉丁语 Caligo），用户随后在 CNIPA 检索 `NEBRIGO` 第 9/16/42 类无结果。
2. 第二次（最终）：因用户反馈在必应搜索发现 `Nebrigo` 已有人使用，改用日语罗马音自造词 **Kirinagi**（霧 / kiri + 凪 / nagi），英文名为 **Kirinagi Mono SC**，中文名保持「雾栀等宽」。

- **Kirinagi** 为自造复合词，不是日语日常词；字面意象为「雾 + 风平浪静」
- 拼写完全独立于 `WUZHI` 与 `NEBRIGO`
- GitHub 检索 `Kirinagi`：仅个别个人账号/仓库；未发现同名字体
- 网络检索：未发现以 Kirinagi 命名的字体（有少量同人作者昵称）
- CNIPA 对 `KIRINAGI` 的第 9/16/42 类检索尚未完成，发布前需补查
- 提示：官方数据存在一定滞后，且近似判断属专业审查；正式商用前仍建议由代理机构做一次正式检索
