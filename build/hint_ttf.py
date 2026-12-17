"""用 ttfautohint 为整个字体生成 TrueType 字节码提示。

Iosevka 自带拉丁 hinting，但未来荧黑来源的汉字没有任何 TrueType 指令；
合并后再跑 ttfautohint，可以把汉字、框线与拉丁统一到同一套 hinting 指令下，
重点改善 Windows GDI / Terminal 在 10–16 px 小字号的轮廓清晰度。

参数说明：
- `-a nnn`：三种 stem width 模式都用 natural，保持与原来接近的小字号灰度
  （默认 qsq 会让 10–12px 拉丁明显变细，中文偏重）；
- `-l 6 -r 50`：覆盖 6–50 px 的 hint set，终端与编辑器常用字号都在其中；
- `-G 200`：200 px 以上关闭 hinting，不影响大字号显示；
- `-n`：不往 name 表写 ttfautohint 版本信息，保持家族名/版本干净。

用法：
    python build/hint_ttf.py dist/KirinagiMonoSC-Regular.ttf
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_ttfautohint() -> str:
    executable = shutil.which("ttfautohint")
    if executable:
        return executable
    try:
        import ttfautohint  # type: ignore

        package_dir = Path(ttfautohint.__file__).resolve().parent
        for candidate in ("ttfautohint.exe", "ttfautohint"):
            path = package_dir / candidate
            if path.exists():
                return str(path)
    except Exception:
        pass
    raise SystemExit(
        "找不到 ttfautohint：请先 pip install -r requirements.txt（包含 ttfautohint-py）"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="使用 ttfautohint 生成 TrueType 提示")
    parser.add_argument("font", type=Path, help="输入 TTF（原地更新）")
    parser.add_argument("-o", "--output", type=Path, help="输出路径（默认覆盖输入）")
    args = parser.parse_args()

    output = args.output or args.font
    temp = output.with_suffix(".hinting.ttf")
    command = [
        find_ttfautohint(),
        "-a",
        "nnn",
        "-l",
        "6",
        "-r",
        "50",
        "-G",
        "200",
        "-n",
        str(args.font),
        str(temp),
    ]
    print("运行：" + " ".join(command))
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.stdout.strip():
        print(result.stdout.strip())
    if result.returncode != 0:
        if temp.exists():
            temp.unlink()
        print(result.stderr.strip(), file=sys.stderr)
        raise SystemExit(f"ttfautohint 失败（exit {result.returncode}）")
    os.replace(temp, output)
    print(f"已写入 TrueType hinting：{output}（{output.stat().st_size / 1024 / 1024:.2f} MB）")


if __name__ == "__main__":
    main()
