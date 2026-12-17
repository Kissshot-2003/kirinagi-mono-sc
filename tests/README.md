# 测试与样张

测试脚本：

- `tests/test_shaping.py`：HarfBuzz 整形测试（网格、混排、框线、8105 汉字）
- `tests/test_browser_load.py`：Playwright + Edge 真实加载与网格检查（需 `requirements-dev.txt`）
- `tests/test_windows_gdi.ps1`：Windows GDI+ 私有加载与渲染，不改系统字体
- `tests/test_windows_terminal.ps1`：Windows Terminal 真实安装实测（临时安装字体 + 独立 WT 片段 + 截图，结束后自动清理，不改用户 `settings.json`）
- `build/validate.py`：结构、度量、框线、字形标志与命名检查

样张与对比页（浏览器打开，需先构建，字体从 `dist/` 加载）：

- `tests/specimen.html`：由 `python build/make_specimen.py` 生成，检查字号阶梯、汉字对齐、框线连续性与易混字符
- `tests/aspect-compare.html`：汉字长宽比对比
- `tests/weight-compare.html`：思源黑体字重配对对比
- `tests/chamfer-compare.html`：早期切角方案对比
- `tests/geometrize-compare.html`：几何化参数对比
- `tests/skeleton-compare.html`：20 字骨架规则化对比
- `tests/stylize-compare.html`：初版切角对比

提示：无头浏览器直接打开 `file://` 无法加载本地字体，需先在项目根目录启动 `python -m http.server 8765 --bind 127.0.0.1`，再访问 `http://127.0.0.1:8765/tests/...`。
