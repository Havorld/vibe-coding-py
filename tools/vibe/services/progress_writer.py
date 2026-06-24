"""会话流水写入服务：维护 progress.md 的"当前交接"区块与会话追加。

遵循"流水引用状态"原则：本服务只写入会话事件与 Git 客观摘要，
不复制 feature_list.json 的完整状态树。

progress.md 中通过一对锚点注释界定可被自动覆盖的"当前交接"区块：
    <!-- HANDOFF:BEGIN --> ... <!-- HANDOFF:END -->
锚点之外的会话流水永远不会被自动改写。
"""

from __future__ import annotations

from pathlib import Path

from ..utils import io, paths

BEGIN = "<!-- HANDOFF:BEGIN -->"
END = "<!-- HANDOFF:END -->"


def render_handoff(active: list[dict], git: dict[str, str]) -> str:
    """根据活跃功能与 Git 摘要渲染"当前交接"区块内容。"""
    if active:
        lines = [f"- `{f['id']}` — {f.get('title', '')}" for f in active]
        active_block = "\n".join(lines)
    else:
        active_block = "- （当前无进行中的功能）"

    return (
        f"{BEGIN}\n"
        f"## 当前交接（由 `vibe sync` 自动覆盖）\n"
        f"- 同步日期：{io.today()}\n"
        f"- 当前分支：`{git['branch']}`\n"
        f"- 最近提交：{git['last_commit']}\n"
        f"- 未提交改动文件数：{git['changed_files']}\n"
        f"- 进行中的功能：\n{_indent(active_block)}\n"
        f"- 恢复命令：`vibe load-context` / `vibe check`\n"
        f"{END}"
    )


def _indent(block: str) -> str:
    """将多行文本缩进两个空格，作为列表子项。"""
    return "\n".join(f"  {line}" for line in block.splitlines())


def sync_handoff(active: list[dict], git: dict[str, str], root: Path | None = None) -> Path:
    """用最新交接区块覆盖 progress.md 中的锚点区域。

    若文件缺失锚点，则在文件开头插入一个新的交接区块。
    """
    path = paths.progress_path(root)
    content = io.read_text(path)
    new_block = render_handoff(active, git)

    if BEGIN in content and END in content:
        head, _, rest = content.partition(BEGIN)
        _, _, tail = rest.partition(END)
        content = f"{head}{new_block}{tail}"
    else:
        content = f"{new_block}\n\n{content}" if content else new_block + "\n"

    io.write_text(path, content)
    return path
