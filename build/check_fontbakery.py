"""运行 FontBakery universal 质量门（排除有意保留的 file_size 大体积提示）。

用法：
    python build/check_fontbakery.py [dist/KirinagiMonoSC-Regular.ttf ...]

默认检查 dist/ 下的三个字重；任一 FAIL 返回非零退出码。
说明：8105 汉字 + 三字重 TrueType hinting 的体积（约 15–16 MB）超过 FontBakery
默认 9 MB 阈值，属于本项目的已知取舍，因此显式排除 file_size 检查并在 TEST.md 记录。
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common import DIST_DIR, ROOT

DEFAULT_FONTS = [
    DIST_DIR / "KirinagiMonoSC-Regular.ttf",
    DIST_DIR / "KirinagiMonoSC-Medium.ttf",
    DIST_DIR / "KirinagiMonoSC-Bold.ttf",
]
EXCLUDED_CHECKS = ["file_size"]


def display_path(path: Path) -> str:
    """尽量传相对路径：freetype-py 在中文绝对路径下打开文件会失败。"""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def main() -> int:
    parser = argparse.ArgumentParser(description="FontBakery universal 质量门")
    parser.add_argument("fonts", nargs="*", type=Path, default=DEFAULT_FONTS)
    args = parser.parse_args()
    executable = shutil.which("fontbakery")
    if not executable:
        print("未安装 fontbakery：pip install -r requirements-dev.txt", file=sys.stderr)
        return 2
    command = [
        executable,
        "check-universal",
        *[display_path(path) for path in args.fonts],
        "--skip-network",
        "--succinct",
    ]
    for check in EXCLUDED_CHECKS:
        command.extend(["-x", check])
    # freetype_rasterizer 在中文绝对路径下会打开失败（freetype-py 限制），上面已尽量转相对路径；
    # 同时用单进程，避免 15 MB 大字体并行检查时偶发子进程崩溃。
    command.extend(["-l", "FAIL", "-m", "FAIL", "--jobs", "1"])
    print("运行：" + " ".join(command), flush=True)
    result = subprocess.run(command, cwd=ROOT)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
