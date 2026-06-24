"""仓库路径定位工具。

通过向上查找标志文件（pyproject.toml / docs/handoff）来确定仓库根目录，
保证 CLI 在任意子目录下执行都能找到正确的文档真相源。
"""

from __future__ import annotations

from pathlib import Path

# 用于识别仓库根目录的标志：任一存在即视为根。
_ROOT_MARKERS = ("pyproject.toml", "docs/handoff")


def repo_root(start: Path | None = None) -> Path:
    """从 ``start``（默认当前工作目录）向上查找仓库根目录。

    若未找到标志文件，则回退为当前工作目录，避免抛出异常导致 CLI 不可用。
    """
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if any((candidate / marker).exists() for marker in _ROOT_MARKERS):
            return candidate
    return current


def handoff_dir(root: Path | None = None) -> Path:
    """返回 handoff 文档目录 ``docs/handoff``。"""
    return (root or repo_root()) / "docs" / "handoff"


def feature_list_path(root: Path | None = None) -> Path:
    """功能状态唯一真相源路径。"""
    return handoff_dir(root) / "feature_list.json"


def progress_path(root: Path | None = None) -> Path:
    """会话流水日志路径。"""
    return handoff_dir(root) / "progress.md"


def checklist_path(root: Path | None = None) -> Path:
    """收尾门禁清单路径。"""
    return handoff_dir(root) / "checklist.md"
