"""生成浏览器样张，用于目视检查度量、对齐与可读性。

用法：
    python build/make_specimen.py

输出：tests/specimen.html
"""
from __future__ import annotations

import unicodedata
from pathlib import Path
from string import Template

from common import DIST_DIR, TESTS_DIR, load_names

SIZES = [10, 11, 12, 13, 14, 16, 18, 20, 24, 32]

# 框线示例：每行必须是相同的网格宽度（拉丁 1 格，汉字 2 格，框线/方块 1 格）
BOX_LINES = [
    "┌─────────┬─────────┐",
    "│ 雾栀    │ Kirinagi│",
    "├─────────┼─────────┤",
    "│ ▁▂▃▄▅▆▇█│ ░▒▓     │",
    "└─────────┴─────────┘",
]


def grid_width(text: str) -> int:
    """按雾栀的等宽网格计算一行文本占多少格。"""
    width = 0
    for char in text:
        code = ord(char)
        if 0x2500 <= code <= 0x259F:  # 框线元素与方块元素在雾栀中是半格
            width += 1
        elif unicodedata.east_asian_width(char) in ("W", "F"):
            width += 2
        else:
            width += 1
    return width


def check_box_lines() -> None:
    widths = {line: grid_width(line) for line in BOX_LINES}
    if len(set(widths.values())) != 1:
        detail = "；".join(f"{line!r} = {width} 格" for line, width in widths.items())
        raise SystemExit(f"框线示例未对齐：{detail}")

TEMPLATE = Template("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>雾栀等宽新黑 · 样张</title>
<link rel="icon" href="data:,">
<style>
  @font-face {
    font-family: "Kirinagi Specimen";
    src: url("$font_url");
    font-display: block;
    font-weight: 400;
  }
  @font-face {
    font-family: "Kirinagi Specimen";
    src: url("$medium_url");
    font-display: block;
    font-weight: 500;
  }
  @font-face {
    font-family: "Kirinagi Specimen";
    src: url("$bold_url");
    font-display: block;
    font-weight: 700;
  }
  :root { --font: "Kirinagi Specimen", "Cascadia Mono", Consolas, monospace; }
  body {
    font-family: var(--font);
    margin: 2rem auto;
    max-width: 72rem;
    padding: 0 1.5rem;
    line-height: 1.6;
  }
  h2 { margin-top: 2.5rem; border-bottom: 1px solid #ccc; padding-bottom: .3rem; }
  .ladder p { margin: .2rem 0; }
  pre { background: #f6f6f6; padding: 1rem; overflow-x: auto; line-height: 1.5; }
  .ruler { color: #999; }
  .box { white-space: pre; line-height: 1.25; }
  .zoom { font-size: 32px; }
  table.confusables { border-collapse: collapse; width: 100%; max-width: 60rem; }
  table.confusables td, table.confusables th { border: 1px solid #ddd; padding: .35rem .6rem; text-align: left; }
  .badge { display: inline-block; min-width: 3.5rem; color: #666; font-size: .85em; }
  .mono-sample { font-size: 13px; }
</style>
</head>
<body>
<h1>雾栀等宽新黑 · 样张</h1>
<p>等宽新黑体（monospaced neo-grotesque sans-serif）· 字体文件：<code>$font_url</code>（未构建时会回退到系统等宽字体）</p>

<h2>字号阶梯</h2>
<div class="ladder">
$size_ladder
</div>

<h2>拉丁与数字</h2>
<p>The quick brown fox jumps over the lazy dog.</p>
<p>0123456789 ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz</p>
<p class="zoom">0O 1lI rn m — 易混字符放大检查</p>

<h2>易混字符与标点对照</h2>
<table class="confusables">
  <tr><th>项目</th><th>10px</th><th>12px</th><th>14px</th><th>16px</th><th>32px</th></tr>
  <tr><th>0 / O</th><td style="font-size:10px">0 O</td><td style="font-size:12px">0 O</td><td style="font-size:14px">0 O</td><td style="font-size:16px">0 O</td><td style="font-size:32px">0 O</td></tr>
  <tr><th>1 / I / l / | / i</th><td style="font-size:10px">1 I l | i</td><td style="font-size:12px">1 I l | i</td><td style="font-size:14px">1 I l | i</td><td style="font-size:16px">1 I l | i</td><td style="font-size:32px">1 I l | i</td></tr>
  <tr><th>rn / m</th><td style="font-size:10px">rn m</td><td style="font-size:12px">rn m</td><td style="font-size:14px">rn m</td><td style="font-size:16px">rn m</td><td style="font-size:32px">rn m</td></tr>
  <tr><th>6 / 9 / 8</th><td style="font-size:10px">6 9 8</td><td style="font-size:12px">6 9 8</td><td style="font-size:14px">6 9 8</td><td style="font-size:16px">6 9 8</td><td style="font-size:32px">6 9 8</td></tr>
  <tr><th>引号与括号</th><td style="font-size:10px">" ' “ ” ‘ ’ ( ) [ ] {{ }}</td><td style="font-size:12px">" ' “ ” ‘ ’ ( ) [ ] {{ }}</td><td style="font-size:14px">" ' “ ” ‘ ’ ( ) [ ] {{ }}</td><td style="font-size:16px">" ' “ ” ‘ ’ ( ) [ ] {{ }}</td><td style="font-size:32px">" ' “ ” ‘ ’ ( ) [ ] {{ }}</td></tr>
  <tr><th>常用注释字</th><td style="font-size:10px">的是中可以注释行函数</td><td style="font-size:12px">的是中可以注释行函数</td><td style="font-size:14px">的是中可以注释行函数</td><td style="font-size:16px">的是中可以注释行函数</td><td style="font-size:32px">的是中可以注释行函数</td></tr>
</table>

<h2>汉字</h2>
<p>雾里看花，栀子在夜里开花。编程字体的汉字必须与拉丁字符严格对齐。</p>
<p style="font-weight:500">中等字重：雾栀等宽新黑编程字体，终端对齐测试。The quick brown fox 0123456789</p>
<p><b>粗体：雾栀等宽新黑编程字体，终端对齐测试。</b></p>
<p>的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严龙飞</p>

<h2>代码片段</h2>
<pre>fn main() {
    let mut total = 0;
    for i in 0..10 {
        total += i * i;
    }
    println!("合计 = {total}");  // 注释里的中文
}</pre>
<pre>use std::collections::HashMap;

fn count_words(text: &amp;str) -&gt; HashMap&lt;&amp;str, usize&gt; {
    let mut counts = HashMap::new();
    for word in text.split_whitespace() {
        *counts.entry(word).or_insert(0) += 1; // 统计词频：雾栀等宽新黑
    }
    counts
}

fn main() {
    let sample = "The quick brown fox jumps over the lazy dog. 0123456789";
    let stats = count_words(sample);
    println!("0O 1Il|i rn m -> {{stats:?}}"); // 易混字符与中文混排
}</pre>

<h2>对齐标尺（每 10 列一个刻度）</h2>
<pre class="ruler">0123456789|0123456789|0123456789|0123456789|0123456789|</pre>
<pre>abcdefghij|abcdefghij|abcdefghij|abcdefghij|abcdefghij|
汉字汉字汉|字汉字汉字|汉字汉字汉|字汉字汉字|汉字汉字汉|
0123456789|0123456789|0123456789|0123456789|0123456789|</pre>

<h2>框线连续性</h2>
<div class="box">$box</div>
<div class="box">┏━━━━━━━━━┳━━━━━━━━━┓ ╔═════════╦═════════╗</div>
<div class="box">┃ 浅/粗/双┃ 是中可以┃ ║中文对齐 ║ 雾栀等宽║</div>
<div class="box">┣━━━━━━━━━╋━━━━━━━━━┫ ╠═════════╬═════════╣</div>
<div class="box">┃ 的是可以┃ 注释行数┃ ║ 1Il|i   ║ 0O rn m ║</div>
<div class="box">┗━━━━━━━━━┻━━━━━━━━━┛ ╚═════════╩═════════╝</div>

<h2>标点</h2>
<p>全角：，。！？；：「」『』（）【】《》〈〉—…·</p>
<p>半角：, . ! ? ; : ( ) [ ] &lt; &gt; - _ / \\ @ # $$ % ^ &amp; * + = ~ ` |</p>
</body>
</html>
""")


def find_font_url() -> str:
    names = load_names()
    stem = Path(names["fileName"]).stem
    candidates = sorted(DIST_DIR.glob(f"{stem}.*"))
    if candidates:
        return f"../dist/{candidates[0].name}"
    return f"../dist/{names['fileName']}"


def find_weight_url(regular_url: str, weight: str) -> str:
    """由 Regular 的路径推导其它字重（Medium / Bold）的路径。"""
    path = Path(regular_url)
    return path.with_name(path.name.replace("Regular", weight)).as_posix()


def main() -> None:
    check_box_lines()
    font_url = find_font_url()
    medium_url = find_weight_url(font_url, "Medium")
    bold_url = find_weight_url(font_url, "Bold")
    box = "\n".join(BOX_LINES)
    size_ladder = "\n".join(
        f'<p style="font-size:{size}px">雾栀等宽新黑 Kirinagi Mono {size}px · 0O1lI rn m</p>'
        for size in SIZES
    )
    html = TEMPLATE.substitute(
        font_url=font_url,
        medium_url=medium_url,
        bold_url=bold_url,
        size_ladder=size_ladder,
        box=box,
    )
    TESTS_DIR.mkdir(parents=True, exist_ok=True)
    output = TESTS_DIR / "specimen.html"
    output.write_text(html, encoding="utf-8")
    print(f"已生成：{output}")


if __name__ == "__main__":
    main()
