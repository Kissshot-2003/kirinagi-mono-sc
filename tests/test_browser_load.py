"""浏览器加载与网格回归测试（需要 playwright + 本机 Edge/Chromium）。

用法：
    pip install playwright
    python tests/test_browser_load.py

检查：
- Regular / Medium / Bold 都能通过浏览器的 OTS 校验并成功加载（FontFace.load）
- 没有 OTS / 字体解码报错
- 16px 下 10 个拉丁字符、5 个汉字、10 个框线字符宽度完全相等
"""
from __future__ import annotations

import shutil
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
FONTS = {
    "Regular": "KirinagiMonoSC-Regular.ttf",
    "Medium": "KirinagiMonoSC-Medium.ttf",
    "Bold": "KirinagiMonoSC-Bold.ttf",
}
EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):  # noqa: A002
        pass


def start_server() -> tuple[ThreadingHTTPServer, str]:
    handler = partial(QuietHandler, directory=str(ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def find_browser() -> str | None:
    for candidate in EDGE_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return shutil.which("msedge") or shutil.which("msedge.exe")


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("SKIP 未安装 playwright（pip install playwright）")
        return 0

    for name, file in FONTS.items():
        if not (DIST / file).exists():
            print(f"FAIL 缺少构建产物：dist/{file}")
            return 1

    server, base = start_server()
    errors: list[str] = []
    try:
        with sync_playwright() as p:
            executable = find_browser()
            launch_args = {"headless": True}
            if executable:
                launch_args["executable_path"] = executable
            try:
                browser = p.chromium.launch(**launch_args)
            except Exception as exc:  # 浏览器缺失时跳过而不是误报失败
                print(f"SKIP 无法启动浏览器：{exc}")
                return 0

            page = browser.new_page(viewport={"width": 1200, "height": 800})
            logs: list[str] = []
            page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}")
                    if m.type in ("warning", "error") else None)
            page.goto(f"{base}/tests/specimen.html", wait_until="networkidle")
            page.evaluate("document.fonts.ready")

            for style, file in FONTS.items():
                result = page.evaluate(
                    """async ({style, file}) => {
                        const family = 'KirinagiTest' + style;
                        try {
                            const face = new FontFace(family, 'url(/dist/' + file + ')');
                            const loaded = await face.load();
                            document.fonts.add(loaded);
                            const probe = (text) => {
                                const span = document.createElement('span');
                                span.style.font = '16px "' + family + '", monospace';
                                span.style.whiteSpace = 'pre';
                                span.textContent = text;
                                document.body.appendChild(span);
                                const width = span.getBoundingClientRect().width;
                                span.remove();
                                return width;
                            };
                            return {
                                status: loaded.status,
                                latin: probe('0123456789'),
                                cjk: probe('汉字汉字汉'),
                                box: probe('──────────'),
                                mixed: probe('a中b'),
                            };
                        } catch (err) {
                            return {error: String(err && err.message || err)};
                        }
                    }""",
                    {"style": style, "file": file},
                )
                if "error" in result:
                    errors.append(f"{style} 加载失败：{result['error']}")
                    continue
                if result["status"] != "loaded":
                    errors.append(f"{style} 状态异常：{result['status']}")
                if abs(result["latin"] - result["cjk"]) > 0.01:
                    errors.append(
                        f"{style} 网格不等宽：10 拉丁={result['latin']}，5 汉字={result['cjk']}"
                    )
                if abs(result["latin"] - result["box"]) > 0.01:
                    errors.append(
                        f"{style} 框线不等宽：{result['box']}，应为 {result['latin']}"
                    )
                if abs(result["mixed"] - result["latin"] * 0.4) > 0.01:
                    errors.append(f"{style} 混排宽度异常：a中b={result['mixed']}")
                print(
                    f"{style}: status={result['status']} "
                    f"latin10={result['latin']} cjk5={result['cjk']} "
                    f"box10={result['box']} mixed={result['mixed']}"
                )

            for entry in logs:
                if "OTS" in entry or "Failed to decode" in entry or "404" in entry:
                    errors.append(f"浏览器日志：{entry}")
            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    if errors:
        print("FAIL")
        for error in errors:
            print("  -", error)
        return 1
    print("PASS 浏览器加载与网格检查通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
