"""Git 信息采集服务：提供分支、最近提交与工作区状态摘要。

仅做只读采集，用于把"客观仓库事实"写入 progress.md，不修改 Git 状态。
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from ..utils import paths


def _run(args: list[str], root: Path) -> str:
    """执行 git 子命令并返回标准输出；失败时返回空字符串。"""
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
    except FileNotFoundError:
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def summary(root: Path | None = None) -> dict[str, str]:
    """返回当前分支、最近一次提交与改动文件数的摘要。"""
    root = root or paths.repo_root()
    branch = _run(["rev-parse", "--abbrev-ref", "HEAD"], root) or "unknown"
    last_commit = _run(["log", "-1", "--pretty=%h %s"], root) or "无提交记录"
    status = _run(["status", "--porcelain"], root)
    changed = len([line for line in status.splitlines() if line.strip()])
    return {
        "branch": branch,
        "last_commit": last_commit,
        "changed_files": str(changed),
    }
