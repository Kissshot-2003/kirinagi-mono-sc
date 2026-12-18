"""雾栀字体构建的公共模块：路径、配置与辅助函数。"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
SOURCES_DIR = ROOT / "sources"
LATIN_DIR = SOURCES_DIR / "latin"
CJK_DIR = SOURCES_DIR / "cjk-glow"
DIST_DIR = ROOT / "dist"
TESTS_DIR = ROOT / "tests"


def load_config(file_name: str) -> dict[str, Any]:
    """读取 config/ 下的 JSON 配置。"""
    path = CONFIG_DIR / file_name
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def load_names() -> dict[str, Any]:
    return load_config("names.json")


def load_metrics() -> dict[str, Any]:
    return load_config("metrics.json")


def ensure_dist() -> Path:
    """确保 dist/ 存在并返回其路径。"""
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    return DIST_DIR
