"""雾栀等宽新黑（Kirinagi Mono SC）统一构建入口。

流程（每个字重各跑一遍）：
  裁剪汉字子集 → CFF 转 TrueType → 调整长宽比 → 微调汉字墨量（侵蚀）
  → 曲线折线化 → 汉字网格居中/溢出修正 → 合并拉丁 → 改名 → 统一度量
  → 重建框线 → 拉丁收紧与引号对齐 → 清理字形标志 → ttfautohint
  → 结构校验 → 生成样张 → 打包发布版

用法：
    python build/build.py                      # 构建 Regular / Medium / Bold 并打包
    python build/build.py --styles Regular     # 只重建一个字重
    python build/build.py --skip-package       # 不生成 zip
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common import DIST_DIR, ROOT, load_metrics

PYTHON = sys.executable
LATIN_SOURCES = {
    "Regular": "sources/latin/Iosevka-Regular.ttf",
    "Medium": "sources/latin/Iosevka-Medium.ttf",
    "Bold": "sources/latin/Iosevka-Bold.ttf",
}
CJK_SOURCES = {
    "Regular": "sources/cjk-glow/GlowSansSC-Normal-Book.otf",
    "Medium": "sources/cjk-glow/GlowSansSC-Normal-Medium.otf",
    "Bold": "sources/cjk-glow/GlowSansSC-Normal-Bold.otf",
}
STYLE_INFO = {
    "Regular": ("常规", 400),
    "Medium": ("中等", 500),
    "Bold": ("粗体", 700),
}
SCALE_X = 1.03
SCALE_Y = 0.834
CENTER_Y = 318
TOLERANCE = 8


def find_otf2ttf() -> list[str]:
    executable = shutil.which("otf2ttf")
    if executable:
        return [executable]
    fallback = Path(PYTHON).parent / "Scripts" / "otf2ttf.exe"
    if fallback.exists():
        return [str(fallback)]
    return [PYTHON, "-m", "otf2ttf"]


def run(command: list[str], label: str) -> None:
    print(f"==> {label}", flush=True)
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode != 0:
        raise SystemExit(f"{label} 失败（exit {result.returncode}）")


def python_script(script: str, *args: str) -> list[str]:
    return [PYTHON, str(ROOT / "build" / script), *map(str, args)]


def build_style(style: str, metrics: dict) -> None:
    name_zh, weight_class = STYLE_INFO[style]
    tag = style.lower()
    latin = ROOT / LATIN_SOURCES[style]
    cjk = ROOT / CJK_SOURCES[style]
    for label, path in (("拉丁", latin), ("汉字", cjk)):
        if not path.exists():
            raise SystemExit(f"缺少{label}基础字体：{path}（见 sources/README.md）")
    erode = float(metrics["cjkErode"][style])
    dist = DIST_DIR

    run(
        python_script(
            "subset_font.py", cjk,
            "--text-file", "data/general-standard-8105.txt",
            "--text-file", "data/test-chars.txt",
            "--unicodes", "0x3000-0x303F,0xFF01-0xFF60",
            "--exclude-from", latin,
            "--drop-tables", "GSUB,GPOS,GDEF,BASE,vhea,vmtx",
            "-o", dist / f"cjk-{tag}-subset.otf",
        ),
        f"裁剪汉字子集（{style}）",
    )
    run(
        [*find_otf2ttf(), str(dist / f"cjk-{tag}-subset.otf"), "-o", str(dist / f"cjk-{tag}-subset.ttf"), "--overwrite"],
        f"CFF 转 TrueType（{style}）",
    )
    run(
        python_script(
            "scale_glyphs.py", dist / f"cjk-{tag}-subset.ttf",
            "-o", dist / f"cjk-{tag}-scaled.ttf",
            "--scale-x", SCALE_X, "--scale-y", SCALE_Y, "--center-y", CENTER_Y, "--cjk-only",
        ),
        f"调整汉字长宽比（{style}）",
    )
    run(
        python_script(
            "adjust_cjk_weight.py", dist / f"cjk-{tag}-scaled.ttf",
            "-o", dist / f"cjk-{tag}-weighted.ttf", "--erode", erode,
        ),
        f"微调汉字墨量（{style}，erode={erode:g}）",
    )
    run(
        python_script(
            "geometrize.py", dist / f"cjk-{tag}-weighted.ttf",
            "-o", dist / f"cjk-{tag}-styled.ttf", "--tolerance", TOLERANCE,
        ),
        f"几何化造型（{style}）",
    )
    run(
        python_script(
            "center_cjk.py", dist / f"cjk-{tag}-styled.ttf",
            "-o", dist / f"cjk-{tag}-centered.ttf",
        ),
        f"汉字居中与溢出修正（{style}）",
    )
    run(
        python_script(
            "merge_fonts.py", "--latin", latin, "--cjk", dist / f"cjk-{tag}-centered.ttf",
            "-o", dist / f"merged-{tag}.ttf",
        ),
        f"合并拉丁与汉字（{style}）",
    )
    run(
        python_script(
            "rename_font.py", dist / f"merged-{tag}.ttf",
            "-o", dist / f"KirinagiMonoSC-{style}.ttf",
            "--style", style, "--style-zh", name_zh,
            "--postscript", f"KirinagiMonoSC-{style}",
            "--weight-class", weight_class,
        ),
        f"改名与写入元数据（{style}）",
    )
    run(
        python_script("fix_metrics.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"统一度量（{style}）",
    )
    run(
        python_script("flatten_nested.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"展开嵌套复合字形（{style}）",
    )
    run(
        python_script("align_boxdrawing.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"框线对齐行框（{style}）",
    )
    run(
        python_script("normalize_boxdrawing.py", dist / f"KirinagiMonoSC-{style}.ttf", "--style", style),
        f"重建框线与制表符（{style}）",
    )
    run(
        python_script("polish_latin.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"拉丁小写收紧与引号对齐（{style}）",
    )
    run(
        python_script("clean_glyf_flags.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"清理字形标志（{style}）",
    )
    run(
        python_script("hint_ttf.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"生成 TrueType Hinting（{style}）",
    )
    run(
        python_script("finalize.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"发布前收尾（{style}）",
    )
    run(
        python_script("validate.py", dist / f"KirinagiMonoSC-{style}.ttf"),
        f"校验（{style}）",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="构建雾栀等宽新黑")
    parser.add_argument(
        "--styles",
        nargs="+",
        choices=["Regular", "Medium", "Bold"],
        default=["Regular", "Medium", "Bold"],
        help="要构建的字重（默认全部）",
    )
    parser.add_argument("--skip-specimen", action="store_true", help="跳过样张生成")
    parser.add_argument("--skip-package", action="store_true", help="跳过发布包打包")
    args = parser.parse_args()

    metrics = load_metrics()
    for style in args.styles:
        build_style(style, metrics)

    if not args.skip_specimen:
        run(python_script("make_specimen.py"), "生成样张")
    if not args.skip_package:
        run(python_script("package_release.py"), "打包发布版")

    print(
        "完成："
        + "、".join(f"dist/KirinagiMonoSC-{style}.ttf" for style in args.styles)
    )


if __name__ == "__main__":
    main()
