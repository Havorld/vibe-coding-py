"""progress_writer 流水写入测试。"""

from __future__ import annotations

from pathlib import Path

from tools.vibe.services import progress_writer

_GIT = {"branch": "main", "last_commit": "abc123 init", "changed_files": "2"}


def test_sync_replaces_anchor_block(handoff_repo: Path) -> None:
    progress_writer.sync_handoff([{"id": "f-001", "title": "功能一"}], _GIT, root=handoff_repo)
    text = (handoff_repo / "docs" / "handoff" / "progress.md").read_text(encoding="utf-8")
    assert "abc123 init" in text
    assert "f-001" in text
    # 锚点外的手写内容必须保留。
    assert "手写内容不应被覆盖" in text
    # 锚点仍成对存在，未被破坏。
    assert text.count(progress_writer.BEGIN) == 1
    assert text.count(progress_writer.END) == 1


def test_sync_inserts_when_no_anchor(tmp_path: Path) -> None:
    handoff = tmp_path / "docs" / "handoff"
    handoff.mkdir(parents=True)
    (handoff / "progress.md").write_text("# 无锚点文件\n", encoding="utf-8")
    progress_writer.sync_handoff([], _GIT, root=tmp_path)
    text = (handoff / "progress.md").read_text(encoding="utf-8")
    assert progress_writer.BEGIN in text
    assert "# 无锚点文件" in text
