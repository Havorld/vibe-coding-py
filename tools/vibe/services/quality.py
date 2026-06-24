"""代码质量服务：封装 lint / 格式化 / 测试的外部命令调用。

让 `vibe lint`、`vibe fmt`、`vibe test` 与 hook / pre-commit / CI 走同一套
工具与执行顺序，保证四处同源。工具缺失时返回友好错误码而非抛异常。
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..utils import paths

# 质量检查覆盖的代码目录：模板工具 + 业务代码。
TARGETS = ["tools", "src"]


def _run(cmd: list[str], root: Path) -> int:
    """在仓库根目录执行命令，回显输出并返回退出码。"""
    print(f"$ {' '.join(cmd)}")
    return subprocess.run(cmd, cwd=root, check=False).returncode


def _ensure(tool: str) -> int | None:
    """检查工具是否可用；缺失返回提示码 127，可用返回 None。"""
    if shutil.which(tool) is None:
        print(f"❌ 未找到 {tool}，请先执行：pip install -r requirements-dev.txt")
        return 127
    return None


def run_lint(root: Path | None = None) -> int:
    """只读检查：ruff lint + 格式化检查。任一失败即返回非零。"""
    root = root or paths.repo_root()
    if (code := _ensure("ruff")) is not None:
        return code
    rc = _run(["ruff", "check", *TARGETS], root)
    rc |= _run(["ruff", "format", "--check", *TARGETS], root)
    return rc


def run_format(root: Path | None = None) -> int:
    """就地修复：ruff check --fix 后 ruff format，顺序与 pre-commit 一致。"""
    root = root or paths.repo_root()
    if (code := _ensure("ruff")) is not None:
        return code
    rc = _run(["ruff", "check", "--fix", *TARGETS], root)
    rc |= _run(["ruff", "format", *TARGETS], root)
    return rc


def run_tests(root: Path | None = None) -> int:
    """运行 pytest（配置见 pyproject.toml 的 [tool.pytest.ini_options]）。"""
    root = root or paths.repo_root()
    if (code := _ensure("pytest")) is not None:
        return code
    return _run(["pytest"], root)
