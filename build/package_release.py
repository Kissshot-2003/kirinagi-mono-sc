"""打包发布版：字体 + 许可证 + 说明 + 样张，并生成 zip。

用法：
    python build/package_release.py
"""
from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path
from string import Template

from common import DIST_DIR, ROOT, load_names
from make_specimen import BOX_LINES, check_box_lines

FONT_FILES = [
    "KirinagiMonoSC-Regular.ttf",
    "KirinagiMonoSC-Medium.ttf",
    "KirinagiMonoSC-Bold.ttf",
]

README_TEMPLATE = Template("""# 雾栀等宽新黑 Kirinagi Mono SC $version

面向中文编程场景的开源免费等宽新黑体（monospaced neo-grotesque sans-serif），覆盖拉丁字母、数字、符号与《通用规范汉字表》8105 个汉字。

## 包含文件

- `KirinagiMonoSC-Regular.ttf`
- `KirinagiMonoSC-Medium.ttf`
- `KirinagiMonoSC-Bold.ttf`
- `OFL.txt`：SIL Open Font License 1.1
- `CREDITS.md`：基础字体与版权说明
- `specimen.html`：浏览器样张

## 规格

- 家族名：Kirinagi Mono SC / 雾栀等宽新黑
- 风格：等宽新黑体（monospaced neo-grotesque sans-serif）
- unitsPerEm：1000
- 拉丁步进：500
- 汉字与全角标点：1000（恰好两个单元格）
- 字形来源：Iosevka 34.9.2（拉丁）+ 未来荧黑 Glow Sans SC Normal 0.93（汉字），经长宽比与几何化调整
- 版权声明见字体的 name 表与 `OFL.txt`

## 安装

- Windows：右键字体文件 → 安装
- macOS：双击后用「字体册」安装
- Linux：复制到 `~/.local/share/fonts` 后运行 `fc-cache -f`

## 许可证

以 SIL Open Font License 1.1 发布，可自由使用、修改、再分发。
保留字体名：`Kirinagi`、`雾栀`（修改版不得在主要字体名中使用）；衍生字体也不得使用基础字体的保留字体名（如思源黑体的 `Source`）。
基础字体的完整版权声明见 `OFL.txt` 与 `CREDITS.md`。
""")

SPECIMEN_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>雾栀等宽新黑 $version · 样张</title>
<link rel="icon" href="data:,">
<style>
  @font-face { font-family: "Kirinagi"; src: url("KirinagiMonoSC-Regular.ttf"); font-weight: 400; }
  @font-face { font-family: "Kirinagi"; src: url("KirinagiMonoSC-Medium.ttf"); font-weight: 500; }
  @font-face { font-family: "Kirinagi"; src: url("KirinagiMonoSC-Bold.ttf"); font-weight: 700; }
  body { font-family: "Kirinagi", "Cascadia Mono", Consolas, monospace; margin: 2rem auto; max-width: 64rem; padding: 0 1.5rem; line-height: 1.6; }
  h2 { margin-top: 2rem; border-bottom: 1px solid #ddd; padding-bottom: .3rem; }
  pre { background: #f6f6f6; padding: 1rem; overflow-x: auto; line-height: 1.5; }
  .ruler { color: #999; }
  .box { white-space: pre; line-height: 1.25; }
</style>
</head>
<body>
<h1>雾栀等宽新黑 · $version</h1>
<p>等宽新黑体 · Kirinagi Mono SC Regular / Medium / Bold</p>

<h2>字形与混排</h2>
<p style="font-size:14px">雾栀等宽新黑 Kirinagi Mono：编程字体 must align 终端 grid 0123。</p>
<p style="font-size:24px">永字八法：口日目田国。The quick brown fox.</p>
<p><span style="font-weight:400">常规 Regular</span> · <span style="font-weight:500">中等 Medium</span> · <b>粗体 Bold</b> · 0O 1lI rn m</p>

<h2>代码</h2>
<pre>fn main() {
    let mut total = 0;
    for i in 0..10 {
        total += i * i;
    }
    println!("合计 = {total}");  // 注释里的中文
}</pre>

<h2>对齐标尺</h2>
<pre class="ruler">0123456789|0123456789|0123456789|0123456789|</pre>
<pre>abcdefghij|abcdefghij|abcdefghij|abcdefghij|
汉字汉字汉|字汉字汉字|汉字汉字汉|字汉字汉字|</pre>

<h2>框线</h2>
<div class="box">$box</div>
</body>
</html>
""")


def main() -> None:
    parser = argparse.ArgumentParser(description="打包雾栀发布版")
    parser.add_argument("--output", type=Path, default=DIST_DIR / "release", help="输出目录")
    args = parser.parse_args()

    check_box_lines()
    names = load_names()
    version = names["version"]
    staging = args.output / f"KirinagiMonoSC-{version}"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    for file in FONT_FILES:
        source = DIST_DIR / file
        if not source.exists():
            raise SystemExit(f"缺少构建产物：{source}（请先运行 build.ps1）")
        shutil.copy2(source, staging / file)

    shutil.copy2(ROOT / "LICENSE", staging / "OFL.txt")
    shutil.copy2(ROOT / "AUTHORS.md", staging / "CREDITS.md")
    (staging / "README.md").write_text(
        README_TEMPLATE.substitute(version=version), encoding="utf-8"
    )
    (staging / "specimen.html").write_text(
        SPECIMEN_TEMPLATE.substitute(version=version, box="\n".join(BOX_LINES)),
        encoding="utf-8",
    )

    archive = args.output / f"KirinagiMonoSC-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(staging.rglob("*")):
            if path.is_file():
                bundle.write(path, path.relative_to(staging.parent))

    print(f"已输出：{staging}")
    print(f"已输出：{archive}（{archive.stat().st_size / 1024 / 1024:.1f} MB）")


if __name__ == "__main__":
    main()
