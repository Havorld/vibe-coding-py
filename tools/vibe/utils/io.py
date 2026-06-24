"""文件读写与时间工具：集中处理 JSON / 文本读写，统一编码与格式。"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


def today() -> str:
    """返回本地日期字符串（YYYY-MM-DD），用于状态与流水时间戳。"""
    return date.today().isoformat()


def read_json(path: Path) -> dict[str, Any]:
    """读取 JSON 文件为字典；文件不存在时抛出 FileNotFoundError。"""
    with path.open("r", encoding="utf-8") as fp:
        return json.load(fp)


def write_json(path: Path, data: dict[str, Any]) -> None:
    """以 2 空格缩进、保留中文（非 ASCII）写回 JSON，并保证末尾换行。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fp:
        json.dump(data, fp, ensure_ascii=False, indent=2)
        fp.write("\n")


def read_text(path: Path) -> str:
    """读取文本文件；文件不存在时返回空字符串。"""
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    """写入文本文件，自动创建父目录。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
