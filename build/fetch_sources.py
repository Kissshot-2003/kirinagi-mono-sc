"""下载并解压构建所需的基础字体到 sources/ 目录。

- Iosevka 34.9.2 PkgTTF（约 178 MB）：只解压 Regular / Medium / Bold 三个 TTF
- 未来荧黑 Glow Sans SC Normal v0.93（约 67 MB）：只解压 Book / Medium / Bold 三个 OTF

用法：
    python build/fetch_sources.py
"""
from __future__ import annotations

import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_DIR = ROOT / "sources"

PACKAGES = [
    {
        "label": "Iosevka 34.9.2",
        "url": "https://github.com/be5invis/Iosevka/releases/download/v34.9.2/PkgTTF-Iosevka-34.9.2.zip",
        "target": SOURCES_DIR / "latin",
        "files": ["Iosevka-Regular.ttf", "Iosevka-Medium.ttf", "Iosevka-Bold.ttf"],
    },
    {
        "label": "Glow Sans SC Normal v0.93",
        "url": "https://github.com/welai/glow-sans/releases/download/v0.93/GlowSansSC-Normal-v0.93.zip",
        "target": SOURCES_DIR / "cjk-glow",
        "files": [
            "GlowSansSC-Normal-Book.otf",
            "GlowSansSC-Normal-Medium.otf",
            "GlowSansSC-Normal-Bold.otf",
        ],
    },
]


def download(url: str, destination: Path) -> None:
    print(f"下载：{url}")
    request = urllib.request.Request(url, headers={"User-Agent": "kirinagi-mono-sc-build/0.2"})
    with urllib.request.urlopen(request) as response, destination.open("wb") as handle:
        total = int(response.headers.get("Content-Length") or 0)
        downloaded = 0
        last_report = 0
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            handle.write(chunk)
            downloaded += len(chunk)
            if downloaded - last_report >= 32 * 1024 * 1024:
                last_report = downloaded
                if total:
                    print(f"  {downloaded / 1048576:.0f}/{total / 1048576:.0f} MB")
        if total and downloaded != total:
            raise RuntimeError(f"下载不完整：{downloaded}/{total} 字节，请检查网络后重试")
        print(f"  完成：{downloaded / 1048576:.1f} MB")


def main() -> int:
    for package in PACKAGES:
        target: Path = package["target"]
        wanted: list[str] = package["files"]
        target.mkdir(parents=True, exist_ok=True)
        missing = [name for name in wanted if not (target / name).exists()]
        if not missing:
            print(f"{package['label']}：已存在，跳过。")
            continue
        with tempfile.TemporaryDirectory(prefix="kirinagi-sources-") as temp_dir:
            archive = Path(temp_dir) / "package.zip"
            download(package["url"], archive)
            with zipfile.ZipFile(archive) as bundle:
                by_name = {}
                for member in bundle.namelist():
                    base = Path(member).name
                    if base in wanted:
                        by_name[base] = member
                absent = [name for name in wanted if name not in by_name]
                if absent:
                    print(f"压缩包缺少文件：{absent}", file=sys.stderr)
                    print("包内文件示例：" + ", ".join(bundle.namelist()[:15]), file=sys.stderr)
                    return 1
                for name in wanted:
                    output = target / name
                    with bundle.open(by_name[name]) as source, output.open("wb") as handle:
                        shutil.copyfileobj(source, handle)
                    print(f"  已解压：{output.relative_to(ROOT)}")
    print("基础字体准备完成。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
